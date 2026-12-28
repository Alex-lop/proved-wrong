"""Nebius Token Factory client: standard library only, one shared spend ledger, a hard stop.

    from nebius import chat
    r = chat("nvidia/Nemotron-3.5-Super-VL", [{"role": "user", "content": "hi"}], max_tokens=2000)
    r["text"], r["reasoning"], r["cost"], r["usage"], r["finish"], r["id"]

The key comes from NEBIUS_API_KEY and nowhere else. It is never printed, saved or put in an error.
Before each call the worst possible cost is reserved in the ledger under a file lock, so parallel callers
cannot pass the stop together. The real cost replaces the reservation when the reply arrives. If a call dies
in a way that might still be billed, its whole reservation stays charged.

    python3 nebius.py [who]    settled and reserved, by model or by who
    python3 nebius.py models   models, prices per million tokens, context
"""
import fcntl, json, os, random, sys, time, urllib.error, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1")
LEDGER = os.environ.get("SPEND_LEDGER", os.path.join(HERE, "spend.jsonl"))
CALLS = os.path.join(HERE, "calls")
HARD_STOP = min(19.0, float(os.environ.get("SPEND_LIMIT_USD", 19)))  # the variable can lower it, never raise it
SANDBOX_STOP = 0.0  # was 5.0. The lead's rule at 02:05: no sandbox until the board runs are done
RUN_STOP = 5.50  # all board runs together (who starts with "run:"), also part of HARD_STOP
RUN_SINCE = "2026-12-28T02:05"  # "run:" lines before this are development runs from the second model pass
UNKNOWN = {"in": 10.0, "cached": 10.0, "out": 50.0}  # dollars per million; above every listed price on 28 Dec 2026


class NebiusError(Exception):
    pass


class HardStop(NebiusError):
    pass


class _Busy(Exception):
    """It would fit once calls already in flight settle at their real cost."""


def _key():
    k = os.environ.get("NEBIUS_API_KEY", "").strip()
    if not k:
        raise NebiusError("NEBIUS_API_KEY is not set")
    if not all(33 <= ord(c) <= 126 for c in k):  # Python's own error would quote such a key in a form scrub() can't find
        raise NebiusError("NEBIUS_API_KEY has a space, a line break or another character that no key has")
    return k


def scrub(s):
    k = os.environ.get("NEBIUS_API_KEY", "").strip()
    return s.replace(k, "[key]") if k else s


class _NoRedirect(urllib.request.HTTPRedirectHandler):  # urllib would send the key along to the new host
    def redirect_request(self, *a):
        return None


_open = urllib.request.build_opener(_NoRedirect).open


def _http(path, body=None, timeout=60):
    req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + _key(), "Content-Type": "application/json",
                                          "User-Agent": "python"})
    with _open(req, timeout=timeout) as r:
        return json.loads(scrub(r.read().decode()))


def models(refresh=False):
    """{id: {in, cached, out, context, modality}}, prices in dollars per million tokens, cached for a day."""
    f = os.path.join(HERE, "models.json")
    if not refresh and os.path.exists(f) and time.time() - os.path.getmtime(f) < 86400:
        return json.load(open(f))
    out = {}
    for m in _http("/models?verbose=true")["data"]:
        p = m.get("pricing") or {}
        g = lambda name, other: float(p[name]) * 1e6 if p.get(name) not in (None, "") else other
        inp = g("prompt", UNKNOWN["in"])
        out[m["id"]] = {"in": inp, "cached": g("input_cache_read", inp), "out": g("completion", UNKNOWN["out"]),
                        "context": m.get("context_length"), "modality": (m.get("architecture") or {}).get("modality")}
    tmp = f"{f}.{os.getpid()}"
    json.dump(out, open(tmp, "w"), indent=1)
    os.replace(tmp, f)
    return out


def price(model):
    try:
        return models().get(model, UNKNOWN)
    except (OSError, ValueError, NebiusError):
        return UNKNOWN


def is_run(e):
    return e.get("who", "").startswith("run:") and e.get("t", "9") >= RUN_SINCE


def _ledger(entry=None, reserve=0.0):
    """Under the lock: read the total, refuse if entry's reservation would pass a stop, else append entry."""
    fd = os.open(LEDGER, os.O_RDWR | os.O_CREAT, 0o644)
    with os.fdopen(fd, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        last = {}
        for line in f:
            e = json.loads(line)
            last[e["id"]] = e  # a later line for the same call replaces its reservation
        rows = list(last.values())
        if reserve:
            for name, stop, mine in (("everything", HARD_STOP, rows),
                                     ("sandboxes", SANDBOX_STOP, [e for e in rows if e["model"] == "sandbox"] if entry["model"] == "sandbox" else None),
                                     ("board runs", RUN_STOP, [e for e in rows if is_run(e)] if is_run(entry) else None)):
                if mine is None:
                    continue
                total, settled = sum(e["cost"] for e in mine), sum(e["cost"] for e in mine if e["state"] != "reserved")
                if settled + reserve > stop:
                    raise HardStop(f"{name}: spent ${settled:.4f}; this could cost ${reserve:.4f}; the stop is ${stop:.2f}")
                if total + reserve > stop:
                    raise _Busy(f"{name}: ${total - settled:.4f} is reserved by calls in flight; the stop is ${stop:.2f}")
        if entry:
            f.write(json.dumps(entry) + "\n")
            f.flush()
            os.fsync(f.fileno())
        return sum(e["cost"] for e in rows)


def _reserve(row, worst, wait=1200):
    """Write the reservation. If only calls in flight are in the way, wait for them; give up after `wait` seconds."""
    _key()  # a missing or broken key must fail before any money is booked
    end = time.time() + wait
    while True:
        try:
            return _ledger({**row, "state": "reserved", "cost": worst, "pid": os.getpid()}, reserve=worst)
        except _Busy as e:
            if time.time() > end:
                raise HardStop(str(e)) from None
            time.sleep(0.5 + random.random())


def spent():
    return _ledger()


def cost_of(model, usage):
    """Dollars, and output tokens with reasoning included however the server reports it."""
    p = price(model)
    inp = usage.get("prompt_tokens") or 0
    cached = min((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0, inp)
    comp = usage.get("completion_tokens") or 0
    think = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or usage.get("reasoning_tokens") or 0
    out = max(comp, (usage.get("total_tokens") or 0) - inp, think)
    return ((inp - cached) * p["in"] + cached * p["cached"] + out * p["out"]) / 1e6, out, think


def chat(model, messages, max_tokens, who="", save_dir=None, timeout=900, tries=4, **params):
    """One chat completion. Every attempt is in the ledger; the full request and reply go to save_dir/<id>.json."""
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, **params}
    p = price(model)
    # a token is at least one byte, so the byte count is a true upper bound on text input tokens
    inp = len(json.dumps(body, ensure_ascii=False).encode()) * p["in"] / 1e6
    worst = inp + max_tokens * p["out"] / 1e6
    save_dir = save_dir or CALLS
    os.makedirs(save_dir, exist_ok=True)
    for attempt in range(tries):
        cid, t0 = uuid.uuid4().hex[:12], time.time()
        row = {"id": cid, "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "who": who, "model": model}
        _reserve(row, worst)
        try:
            d = _http("/chat/completions", body, timeout)
        except urllib.error.HTTPError as e:
            msg = scrub(e.read().decode(errors="replace"))[:600]
            free = e.code < 500 or e.code in (503, 529)
            quick = e.code in (500, 502) and time.time() - t0 < 20  # an outage: nothing was written yet, so book the input only
            _ledger({**row, "state": f"http {e.code}", "cost": 0.0 if free else inp if quick else worst})
            if e.code in (429, 500, 502, 503, 529) and attempt < tries - 1:
                wait = e.headers.get("Retry-After") or ""
                time.sleep(min(60, float(wait) if wait.isdigit() else 2 ** attempt * 3) + random.random() * 2)
                continue
            raise NebiusError(f"HTTP {e.code} from {model}: {msg}") from None
        except (OSError, ValueError) as e:  # timeout, dropped connection, cut-off JSON: may be billed, so keep it charged
            _ledger({**row, "state": "lost: " + type(e).__name__, "cost": worst})
            raise NebiusError(f"{model}: {type(e).__name__}: {scrub(str(e))[:200]}") from None
        usage = d.get("usage") or {}
        cost, out, think = cost_of(model, usage) if usage.get("prompt_tokens") else (worst, max_tokens, 0)
        ch = (d.get("choices") or [{}])[0]
        m = ch.get("message") or {}
        r = {"id": cid, "model": model, "text": m.get("content") or "",
             "reasoning": m.get("reasoning_content") or m.get("reasoning") or "", "finish": ch.get("finish_reason"),
             "cost": cost, "in_tokens": usage.get("prompt_tokens"), "out_tokens": out, "reasoning_tokens": think,
             "seconds": round(time.time() - t0, 2), "usage": usage}
        _ledger({**row, "state": "ok", "cost": cost, "in": r["in_tokens"], "out": out, "reasoning": think, "s": r["seconds"]})
        with open(os.path.join(save_dir, cid + ".json"), "w") as f:
            json.dump({"t": row["t"], "who": who, "price_per_million": p, "request": body, "result": r, "raw": d}, f, indent=1)
        return r


if __name__ == "__main__":
    if sys.argv[1:] == ["models"]:
        for k, m in sorted(models(refresh=True).items()):
            print(f'{k:45} in ${m["in"]:<6.3g} cached ${m["cached"]:<6.3g} out ${m["out"]:<6.3g} ctx {m["context"]}')
    else:
        last, by = {}, {}
        for line in open(LEDGER) if os.path.exists(LEDGER) else ():
            e = json.loads(line)
            last[e["id"]] = e
        who = sys.argv[1:] == ["who"]
        for e in last.values():
            k = (e["who"].split(":")[0] or "?") if who else e["model"]
            b = by.setdefault(k, [0, 0.0, 0.0])
            b[0] += 1
            b[1 + (e["state"] == "reserved")] += e["cost"]
        for k, (n, c, r) in sorted(by.items(), key=lambda x: -x[1][1]):
            print(f"{k:45} {n:5} calls  ${c:8.4f} settled  ${r:.4f} reserved")
        c, r = sum(b[1] for b in by.values()), sum(b[2] for b in by.values())
        print(f"settled ${c:.4f}, reserved by open calls ${r:.4f}, stop ${HARD_STOP:.2f}")
