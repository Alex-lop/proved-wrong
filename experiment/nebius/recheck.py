"""python3 recheck.py MODEL/SLUG... : asks Lean's judge again about saved results. Needs Docker, no key, no model.

For each result: every answer in the record that got through the first Spec, the proof that the program meets its Spec, and the proof that only one
answer is left (from airtight/). First build the image once, in the folder above this one: docker build -t airtight-lean:4.36.0 lean/tool"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../lean/tool")
import judge
J = lambda v: json.dumps(v, ensure_ascii=False)
if not sys.argv[1:]: sys.exit(__doc__)
bad = 0
def ask(task, model, claims, given):
    with tempfile.TemporaryDirectory() as d:
        for n, t in (("Task", task), ("Model", model)): open(f"{d}/{n}.lean", "w").write(t)
        return judge.check(d, claims, given=given)
def say(ok, *a): global bad; bad += not ok; print("  ok  " if ok else "  FAIL", *a)
for name in sys.argv[1:]:
    r = json.load(open(f"{HERE}/runs/{name}.json")); f = r.get("first_spec"); print(name)
    if not f: print("  no first Spec was saved:", r["label"]); continue
    if f["loopholes"]:
        v = ask(r["task"], f["lean"], [{k: p[k] for k in ("x", "y", "original")} for p in f["loopholes"]], [])
        for p in v.get("pairs", []): say(p["loophole"], f"on input {J(p['x'])} the original gives {J(p['original'])}, and the Spec also accepts {J(p['y'])}")
        if not v["ok"]: say(False, v["errors"])
    else: print(f"  no other answer got through the first Spec, out of {f['judged']} tried on the board (not tried again here)")
    if f["proved"] and r.get("rounds"):
        v = ask(r["task"], r["rounds"][0]["lean"], [], ["meets"]); say(v["ok"] and v["meets"]["proved"], "the program meets its Spec, axioms:", ", ".join(v["meets"]["axioms"]) if v["ok"] else v["errors"])
    if os.path.isdir(f"{HERE}/airtight/{name}"):
        v = judge.check(f"{HERE}/airtight/{name}", []); say(v["ok"] and v["airtight"]["proved"], "only one answer is left, axioms:", ", ".join(v["airtight"]["axioms"]) if v["ok"] and v["airtight"]["proved"] else v)
sys.exit(bool(bad))
