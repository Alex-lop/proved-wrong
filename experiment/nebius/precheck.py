"""slot lean slot docker env SLOTS_HELD=1 python3 precheck.py PART PARTS
No model and no money. For every board folder: run the original on our inputs, then ask Lean itself whether each input is
valid and whether each input and answer reads as its Lean type. Folders are split into PARTS; this does number PART (from 0)."""
import json, os, shutil, sys, tempfile
part, parts = map(int, sys.argv[1:3]); sys.argv = ["precheck"]
import freeze, run
from run import J, here, judge
here.who, here.boxes, bad, todo = "precheck", [], 0, []
DIRS = freeze.folders() + [freeze.LAB + "/lead/functions/split-the-bill/"]
for d in DIRS[part::parts]:
    try:
        r = run.Run("none/none", d, "/none"); o = run.Original(r.d, r.tin, r.tout, run.LIMITS["inputs"])
        todo.append((r, o.examples + o.generated))
        if len(o.generated) < 1000: print("NOTE", r.slug, "only", len(o.generated), "different inputs")
    except Exception as e: bad += 1; print("FAIL", d.split("/")[-2], str(e)[:300])
MODEL = """import Task
def impl (_x : In) : Out := default
def Spec (x : In) (_y : Out) : Prop := valid x = true
instance (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
"""
w = tempfile.mkdtemp(prefix="precheck-")
ev = open(run.LEANTOOL + "/Eval.lean").read().replace("/-CLAUSES-/", "")
script = "ulimit -c 0; "
for i, (r, ps) in enumerate(todo):
    for n, t in (("T", r.task), ("P", "\n".join(J({"x": x, "y": y}) for x, y in ps) + "\n")): open(f"{w}/{n}{i}", "w").write(t)
    script += f"mkdir d{i}; cp T{i} d{i}/Task.lean; cp M d{i}/Model.lean; cp E d{i}/Eval.lean; (cd d{i}; export LEAN_PATH=$PWD; lean -o Task.olean Task.lean >&2 && lean -o Model.olean Model.lean >&2 && lean --run Eval.lean < ../P{i} | sort | uniq -c | sed 's/^/{i} /' | cut -c1-300 | head -4); "
open(w + "/M", "w").write(MODEL); open(w + "/E", "w").write(ev)
rc, out, err = judge.box(w, script, None, 165); shutil.rmtree(w)
got = {}
for l in out.strip("\n").split("\n"): i, n, row = l.split(None, 2); got.setdefault(int(i), []).append((int(n), row))
for i, (r, ps) in enumerate(todo):
    rows = got.get(i, []); ok = sum(n for n, row in rows if '"accepts":true' in row) == len(ps)
    bad += not ok; print("ok  " if ok else "FAIL", r.slug, len(ps), "" if ok else str(rows)[:300])
print("part", part, "bad", bad, "exit", rc, err[-300:] if bad else ""); sys.exit(bool(bad))
