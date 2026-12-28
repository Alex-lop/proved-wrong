"""Run untrusted code away from this machine: a Nebius sandbox VM, or local Docker, both with no network.

    from sandbox import run
    r = run(image, "node a.js", files={"a.js": "..."}, timeout=60, mem_mb=3000)
    r["exit"], r["out"], r["err"], r["timed_out"], r["seconds"], r["op"]

Files go in through stdin as a tar; only one over 500 kB is uploaded first. Every run is disposable.
Sandbox time is charged to the same ledger as model calls. Nebius publishes no sandbox price that we found
(28 Dec 2026, beta), so we charge the larger of the operation's own `cost` field and $1 per VM-hour, and stop at $5.
"""
import base64, io, json, os, subprocess, tarfile, time, urllib.error, urllib.request, uuid, zlib
import nebius
from nebius import NebiusError, _ledger, _open, scrub

SB = "https://api.tokenfactory.nebius.com/sandboxes/v1/"
PER_SECOND = 1 / 3600
RESERVE = 0.0045  # dollars per second of timeout; the `cost` field ran at 0.0043 a second in the heaviest run so far


def _project():
    p = os.environ.get("NEBIUS_PROJECT_ID") or os.environ.get("NEBIUS_AI_PROJECT")
    if not p:
        raise NebiusError("NEBIUS_PROJECT_ID is not set (Token Factory, Project settings)")
    return p


def api(path, body=None, method=None, timeout=60):
    raw = isinstance(body, bytes)
    req = urllib.request.Request(SB + path, method=method, data=body if raw or body is None else json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + nebius._key(), "Project": _project(), "User-Agent": "python",
        "Content-Type": "application/octet-stream" if raw else "application/json"})
    try:
        with _open(req, timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        err = NebiusError(f"sandbox HTTP {e.code}: " + scrub(e.read().decode(errors="replace"))[:400].replace(_project(), "[project]"))
        err.code = e.code
        raise err from None


def _tar(files):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        for name, data in files.items():
            data = data.encode() if isinstance(data, str) else data
            i = tarfile.TarInfo(name)
            i.size, i.mode = len(data), 0o644
            t.addfile(i, io.BytesIO(data))
    return b.getvalue()


def _text(s):
    s = s or {}
    v = s.get("value") or ""
    return base64.b64decode(v).decode(errors="replace") if s.get("encoding") == "base64" else v


def spawn(image, script, stdin=b"", timeout=60, network=False, keep=False, who="", out_bytes=4_000_000):
    """One operation, waited for. keep=True saves the filesystem and returns its uuid in r["image"]."""
    worst = timeout * RESERVE
    row = {"id": uuid.uuid4().hex[:12], "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "who": who, "model": "sandbox"}
    nebius._reserve(row, worst)
    t0, up = time.time(), None
    if len(stdin) > 500_000:  # too big for the request itself (HTTP 413), so upload it first
        try:
            up = api("files", stdin, timeout=120)["uuid"]
        except (OSError, NebiusError):
            _ledger({**row, "state": "refused", "cost": 0.0})
            raise
        stdin, script = b"", "exec < /.stdin.bin\n" + script
    body = {"image": image, "command": script, "shell": True, "disposable": not keep, "timeout": timeout, "truncate_output_at": out_bytes,
            "networking": {"enabled": network}, "stdin": {"value": base64.b64encode(stdin).decode(), "encoding": "base64", "close": True}}
    if up:
        body["files"] = {"/.stdin.bin": {"uuid": up, "mode": "0644"}}
    for attempt in range(6):
        try:
            op = api("instances", body)["uuid"]
            break
        except NebiusError as e:
            if getattr(e, "code", 0) not in (429, 503, 529) or attempt == 5:
                if getattr(e, "code", 0):  # refused outright, nothing ran
                    _ledger({**row, "state": "refused", "cost": 0.0})
                raise
            time.sleep(2 ** attempt)
    wait, misses = 0.25, 0
    while True:
        time.sleep(wait)
        wait = min(2.0, wait * 1.3)
        try:
            d = api("operations/" + op)
            misses = 0
        except (OSError, ValueError, NebiusError):
            misses += 1
            if misses > 8:
                raise NebiusError(f"lost sight of sandbox operation {op}") from None
            continue
        if d["status"] in ("SUCCESS", "FAILED", "CANCELLED"):
            break
        if time.time() - t0 > timeout + 300:
            api("operations/" + op, method="DELETE")
            raise NebiusError(f"sandbox operation {op} never finished; cancelled")
    res = (d.get("metadata") or {}).get("result") or {}
    st, use = res.get("state") or {}, res.get("resources") or {}
    secs = d.get("duration") or time.time() - t0
    cost = max(float(use.get("cost") or 0), secs * PER_SECOND)
    _ledger({**row, "state": d["status"], "cost": cost, "op": op, "s": round(secs, 2), "cost_field": use.get("cost")})
    out, err = res.get("stdout") or {}, res.get("stderr") or {}
    return {"exit": st.get("exit_code"), "signal": st.get("signal"), "timed_out": bool(st.get("timed_out")), "status": d["status"],
            "error": d.get("error"), "out": _text(out), "err": _text(err), "truncated": bool(out.get("truncated") or err.get("truncated")),
            "seconds": round(secs, 2), "wall": round(time.time() - t0, 2), "max_rss_kb": use.get("max_rss"), "op": op,
            "image": d.get("result_image_uuid"), "cost": cost}


def run(image, cmd, files=None, timeout=60, mem_mb=3000, where="nebius", who="", network=False):
    """cmd runs in /work as an unprivileged user, over the given files. mem_mb caps Docker; a Nebius VM has 3.9 GB in all."""
    if where == "nebius":
        script = ("mkdir -p /work && cd /work && tar xzf - --no-same-owner && chown -R 65534:65534 /work && "
                  f"exec setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs env HOME=/tmp sh -c {_q(cmd)}")
        return spawn(image, script, _tar(files or {}), timeout, network=network, who=who)
    t0, name = time.time(), "lab-" + uuid.uuid4().hex[:12]
    argv = ["docker", "run", "--rm", "-i", "--name", name, "--network", "none", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--pids-limit", "256", "--memory", f"{mem_mb or 3000}m", "--memory-swap", f"{mem_mb or 3000}m", "--cpus", "2", "--read-only",
            "--tmpfs", "/work:size=512m,mode=1777", "--tmpfs", "/tmp:size=512m,mode=1777", "--user", "65534:65534", "-e", "HOME=/tmp",
            image, "sh", "-c", f"cd /work && tar xzf - --no-same-owner && timeout -k 2 {timeout} sh -c {_q(cmd)}"]
    slot = os.path.expanduser("~/Desktop/crew/tonight/bin/slot")
    if os.path.exists(slot) and not os.environ.get("SLOTS_HELD"):
        argv = [slot, "docker"] + argv
    p = subprocess.run(argv, input=_tar(files or {}), capture_output=True)
    return {"exit": p.returncode, "signal": None, "timed_out": p.returncode in (124, 137), "status": "SUCCESS", "error": None,
            "out": p.stdout.decode(errors="replace")[:4_000_000], "err": p.stderr.decode(errors="replace")[:4_000_000], "truncated": False,
            "seconds": round(time.time() - t0, 2), "wall": round(time.time() - t0, 2), "max_rss_kb": None, "op": name, "image": None, "cost": 0.0}


def image():
    return open(os.path.join(nebius.HERE, "image", "nebius.txt")).read().strip()


def _q(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


KEEP = ("solution.ndjson", "proved.json")  # the only files that may come back out of a box, by exact name


def box(work, script, stdin=None, timeout=300, who="judge"):
    """Same signature and meaning as docker() in the Lean lane's judge.py, but in a Nebius VM: (exit code, stdout, stderr).
    The files in `work` go in. Only KEEP comes out, read as plain bytes: names, types and sizes are ours, not the VM's."""
    timeout = min(timeout, 170)
    files = {f: open(os.path.join(work, f), "rb").read() for f in sorted(os.listdir(work)) if os.path.isfile(os.path.join(work, f))}
    files[".stdin"], files[".script"] = (stdin or "").encode(), script.encode()
    ask = " ".join(KEEP)
    sh = ("mkdir -p /w && cd /w && tar xzf - --no-same-owner && chown -R 65534:65534 /w && export LEAN_PATH=/w LEAN_NUM_THREADS=4 HOME=/tmp; "
          "P='setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs'; "
          f"$P timeout -k 5 {timeout} bash .script < .stdin > /tmp/o 2> /tmp/e; rc=$?; "
          "emit() { [ -f \"$2\" ] && [ ! -L \"$2\" ] && printf '%s ' \"$1\" && gzip -c \"$2\" | base64 -w0 && echo; }; "
          f"echo rc $rc; emit out /tmp/o; emit err /tmp/e; for f in {ask}; do emit $f /w/$f; done; true")
    r = spawn(image(), sh, _tar(files), timeout + 20, who=who, out_bytes=10_000_000)
    if r["status"] != "SUCCESS" or r["timed_out"] or r["truncated"]:
        why = "timed out" if r["timed_out"] else "output over 10 MB" if r["truncated"] else r["error"] or r["status"]
        return 124 if r["timed_out"] else 125, "", f"no result from the sandbox: {why}"
    got = dict(l.split(" ", 1) for l in r["out"].splitlines() if " " in l)
    if "rc" not in got:
        return 125, "", "no result from the sandbox: no exit code came back"
    def body(k, limit=400_000_000):
        if k not in got: return b""
        d = zlib.decompressobj(31)
        b = d.decompress(base64.b64decode(got[k]), limit)
        if d.unconsumed_tail: raise NebiusError(f"{k} is over {limit} bytes unpacked")
        return b
    for f in KEEP:
        if f in got:
            with open(os.path.join(work, f), "wb") as h: h.write(body(f))
    return int(got["rc"]), body("out").decode(errors="replace"), body("err").decode(errors="replace")
