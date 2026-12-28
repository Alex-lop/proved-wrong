"""python3 airtight.py : saves the "one answer left" proofs, which the board's records leave out, and has the judge check each file again.

It repeats the frozen runner's own one-answer step for every such result, on the proof that is saved in the record. The model's part comes only
from its saved replies: a new call is an error here. The records aren't changed. Results: airtight/<model>/<slug>/{Task,Model,Airtight}.lean and
airtight/index.json. A result that can't be rebuilt is listed there with the reason."""
import glob, json, os, shutil, tempfile
import freeze, labels, run
from run import here, judge
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/airtight"
FOLDER = {json.load(open(d + "/function.json"))["slug"]: d for d in freeze.folders()}

def no_call(*a, **k): raise RuntimeError("this step needs a reply that isn't saved")
run.chat = no_call

def rebuild(path):
    old = json.load(open(path)); rd = old["rounds"][-1]; out = tempfile.mkdtemp(prefix="airtight-")
    s = run.Run(old["model"], FOLDER[old["slug"]], os.path.dirname(os.path.dirname(path)))
    s.path = out + "/scratch.json"  # say() saves here, never over the record
    s.who = here.who = f"run:{s.tag}:{s.slug}"; here.boxes = []; s.stage = "prove"
    tight, log = s.one_answer(rd["lean"], len(old["rounds"]) - 1)
    if not tight: return {"ok": False, "why": "the step did not end with a proof this time"}
    d = s.files(Model=rd["lean"], Airtight="import Model\n" + tight)
    try:
        v = judge.check(d, []); ok = bool(v["ok"] and v["meets"]["proved"] and v["airtight"]["proved"])
        to = f"{OUT}/{s.tag}/{s.slug}"; shutil.rmtree(to, ignore_errors=True); os.makedirs(to)
        for f in ("Task", "Model", "Airtight"): shutil.copy(f"{d}/{f}.lean", to)
    finally: shutil.rmtree(d, ignore_errors=True); shutil.rmtree(out, ignore_errors=True)
    return {"ok": ok, "proved_by": log["proved_by"], "kit_lemmas_used": log["kit_lemmas_used"], "axioms": (v.get("airtight") or {}).get("axioms"), **({} if ok else {"why": str(v)[:600]})}

if __name__ == "__main__":
    f = OUT + "/index.json"; done = json.load(open(f)) if os.path.exists(f) else {}
    for p in sorted(glob.glob(HERE + "/runs/*/*.json")):
        r = json.load(open(p)); k = p.split("/")[-2] + "/" + r["slug"]
        if not r["done"] or labels.by_rules(r)[0] != "airtight" or done.get(k, {}).get("ok"): continue
        try: done[k] = rebuild(p)
        except Exception as e: done[k] = {"ok": False, "why": f"{type(e).__name__}: {e}"[:600]}
        print(k, done[k]); os.makedirs(OUT, exist_ok=True); json.dump(done, open(f, "w"), indent=1)
