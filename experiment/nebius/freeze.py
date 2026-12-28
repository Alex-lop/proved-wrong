"""One hash over everything a result depends on.

    python3 freeze.py write    make freeze.json
    python3 freeze.py          compare the files with freeze.json; exit 1 and name what differs

The runner writes freeze.json's hash into every result and refuses to start a board run if anything differs.
"""
import glob, hashlib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(HERE); FILE = HERE + "/freeze.json"
IMAGES = ["airtight-lean:4.36.0", "lab-lean:4.36.0"]

def folders():
    """The board, in the order it is run: blind 01 to 12, then the picked list."""
    blind = sorted(d for d in glob.glob(LAB + "/lead/blind/*/") if os.path.basename(d[:-1])[:2] <= "12")
    return blind + [f"{LAB}/lead/functions/{f['slug']}/" for f in json.load(open(LAB + "/lead/PICKED.json"))["main"]]

def now():
    own = [f"{HERE}/{n}" for n in ("run.py", "answers.py", "nebius.py", "sandbox.py", "original.mjs", "controls.py", "freeze.py", "board.py", "precheck.py", "image/setup.sh", "image/Dockerfile")]
    files = own + glob.glob(HERE + "/prompts/*.txt") + [LAB + "/lead/PICKED.json", LAB + "/lead/blind/INDEX.json", LAB + "/lean/CONTRACT.md", LAB + "/lean/auto/auto.py", LAB + "/lean/kit/Kit.lean"]
    files += [LAB + "/skeptic/blind_judge.py", *glob.glob(LAB + "/skeptic/docs/*.txt"), *glob.glob(HERE + "/dev/sort/*"), *glob.glob(HERE + "/dev/mirror/*")]  # the judge's question, and what controls.py needs
    files += [f for n in ("*.py", "*.lean", "Dockerfile") for f in glob.glob(f"{LAB}/lean/tool/{n}")]
    for d in folders() + [LAB + "/lead/functions/split-the-bill/"]:
        got = [f for f in glob.glob(d + "**", recursive=True) if os.path.isfile(f)]
        if not {d + "original.js", d + "adapter.js", d + "gen.js", d + "function.json"} <= set(got): sys.exit(f"incomplete folder: {d}")
        files += got
    out = {os.path.relpath(f, LAB): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in files}
    for i in IMAGES: out["docker image " + i] = subprocess.run(["docker", "image", "inspect", "-f", "{{.Id}}", i], capture_output=True, text=True, check=True).stdout.strip()
    return dict(sorted(out.items()))

total = lambda files: hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()

def check():
    if not os.path.exists(FILE): sys.exit("no freeze.json: run `python3 freeze.py write` first")
    was, new = json.load(open(FILE)), now()
    bad = sorted(k for k in was["files"].keys() | new.keys() if was["files"].get(k) != new.get(k))
    if bad or total(was["files"]) != was["sha256"]: sys.exit("REFUSED, these differ from the freeze: " + ", ".join(bad or ["freeze.json itself"]))
    return was["sha256"]

if __name__ == "__main__":
    if sys.argv[1:] == ["write"]:
        import time
        f = now(); json.dump({"sha256": total(f), "written": time.strftime("%Y-%m-%dT%H:%M:%S"), "order": [os.path.relpath(d, LAB) for d in folders()], "files": f}, open(FILE, "w"), indent=1)
    print(check())
