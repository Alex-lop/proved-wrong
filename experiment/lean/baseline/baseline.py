#!/usr/bin/env python3
"""Random testing against our free attacks, by the rule in BASELINE.md (its hash is in BASELINE.md.sha256).
baseline.py RUNS_DIR OUT.json    one line per first Spec; finished lines are kept, so a stopped count goes on where it was."""
import glob, hashlib, json, os, random, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(os.path.dirname(H))
sys.path[:0] = [LAB + "/nebius", LAB + "/lean/tool"]
import judge
_box = judge.box
import run
judge.box = _box                       # plain local Docker, not the runner's own choice of where
J, read = run.J, lambda p: open(p, encoding="utf-8").read()
want = read(H + "/BASELINE.md.sha256").split()[0]
if hashlib.sha256(open(H + "/BASELINE.md", "rb").read()).hexdigest() != want: sys.exit("BASELINE.md is not the rule we fixed")
PLAUSIBLE = os.environ.get("PLAUSIBLE_TAR", H + "/plausible.tar")
FREE = ("small change", "every small answer")

def folders():
    from freeze import folders as f
    return {json.load(open(d + "function.json"))["slug"]: (d, "blind" if "/blind/" in d else "picked") for d in f()}

def inputs(d):
    """The inputs our free attacks used, with the original's answers: the same two lines as Run.attack."""
    s = run.Run("x/x", d, tempfile.mkdtemp())
    o = run.Original(s.d, s.tin, s.tout, run.LIMITS["inputs"]); ex = o.examples; shown = ex[:: max(1, len(ex) // 8)][:8]
    pool = sorted({J(x): (x, y) for x, y in shown + o.examples + o.generated}.values(), key=lambda p: (len(J(p[0])), J(p[0])))
    return pool[:30] + random.Random(1).sample(pool[30:], min(15, max(0, len(pool) - 30)))

def count(rec, d):
    fs = rec["first_spec"]; at = fs["attacks"]
    n = sum(at[k]["judged"] for k in FREE if k in at)
    row = {"n": n, "ours": any(at[k]["accepted"] for k in FREE if k in at), "ours_by": [k for k in FREE if at.get(k, {}).get("accepted")]}
    if not n: return {**row, "skipped": "our free attacks judged nothing"}
    ev = read(LAB + "/lean/tool/Eval.lean")
    wire = ev[ev.index("class Wire"):ev.index("def clauses")]
    task = rec["task"]
    rand = read(H + "/Rand.lean").replace("--WIRE--", wire).replace("/-VALID-/", "valid x" if "def valid" in task else "true")
    w = judge.workdir({"Target.lean": task + "\n" + fs["lean"].replace("import Task\n", ""), "Rand.lean": rand,
                       "in": "\n".join([J({"n": n})] + [J({"x": x, "right": y}) for x, y in inputs(d)]) + "\n"})
    os.link(PLAUSIBLE, w + "/plausible.tar") if os.stat(PLAUSIBLE).st_dev == os.stat(w).st_dev else __import__("shutil").copy(PLAUSIBLE, w)
    sh = "ulimit -c 0; tar xf plausible.tar; lean -M 2500 -o Target.olean Target.lean >&2 || exit 9; " + "; ".join(
         f"timeout -k 2 60 lean -M 2500 --run Rand.lean {m} < in; echo '{{\"end\":\"{m}\",\"exit\":'$?'}}'" for m in ("R1", "R2", "R3"))
    rc, out, err = judge.box(w, sh, timeout=230)
    ls = [json.loads(l) for l in out.split("\n") if l.startswith("{")]
    for m in ("R1", "R2", "R3"):
        rs, end = [l for l in ls if l.get("method") == m], next((l["exit"] for l in ls if l.get("end") == m), None)
        row[m] = {"seeds": rs, "exit": end} if len(rs) == 5 else {"seeds": rs, "exit": end, "couldnt_run": "time limit" if end in (124, 137) else "\n".join(l for l in (out + err).split("\n") if l and not l.startswith("{"))[-1500:]}
    return row

def selftest():
    """Our own two sorts, not results: "is sorted" alone is easy to fool, the repaired one can't be."""
    global inputs
    inputs = lambda d: [([2, 1, 2], [1, 2, 2]), ([3, 1], [1, 3]), ([], []), ([5], [5])]
    for t in ("sort_v1", "sort_v2"):
        m = read(f"{LAB}/lean/tasks/{t}/Model.lean").replace("import Kit\n", "")
        r = count({"task": read(f"{LAB}/lean/tasks/{t}/Task.lean"), "first_spec": {"lean": m, "attacks": {"small change": {"judged": 300, "accepted": 1}}}}, None)
        print(t, {k: (sum(bool(s["found"]) for s in r[k]["seeds"]), r[k]["exit"], r[k].get("couldnt_run"), r[k]["seeds"][:1]) for k in ("R1", "R2", "R3")}, flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]: selftest(); sys.exit()
    runs, out = sys.argv[1:3]; F = folders()
    res = json.load(open(out)) if os.path.exists(out) else {"rule_sha256": want, "plausible": "v4.36.0, 054b228ce0ac61d767c6e71ba73a24728f191b72", "specs": {}}
    for f in sorted(glob.glob(f"{runs}/*/*.json")):
        rec = json.load(open(f)); key = f"{rec['model']}|{rec['slug']}"
        if key in res["specs"] or "first_spec" not in rec: continue
        if rec["slug"] not in F: print("not a board function, left out:", key); continue
        d, group = F[rec["slug"]]
        res["specs"][key] = {"group": group, "spec_sha256": hashlib.sha256(rec["first_spec"]["lean"].encode()).hexdigest(), **count(rec, d)}
        json.dump(res, open(out, "w"), indent=1); print(key, {k: (v if not isinstance(v, dict) else sum(bool(s["found"]) for s in v["seeds"])) for k, v in res["specs"][key].items() if k != "spec_sha256"}, flush=True)
