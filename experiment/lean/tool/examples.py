#!/usr/bin/env python3
"""Our own worked examples, checked against what we expect. Written by Claude: tests of the judge, never results."""
import json, os, sys, judge
T = os.path.join(os.path.dirname(judge.HERE), "tasks")
WANT = {  # folder: (airtight?, [loophole per claim])
    "sort_v1": (None, [True, False]), "sort_v2": (True, [False, False]), "key_value": (True, [False, False]),
    "bill_v1": (None, [True, None, True, False])}
bad = 0
for t, (tight, holes) in WANT.items():
    c = f"{T}/{t}/claims.json"
    r = judge.check(f"{T}/{t}", json.load(open(c)))
    json.dump(r, open(f"{T}/{t}/verdict{'-1kernel' if t == 'bill_v1' else ''}.json", "w"), indent=1, ensure_ascii=False)
    got = ((r["airtight"] or {}).get("proved"), [p.get("loophole") for p in r["pairs"]]) if r["ok"] else r
    ok = got == (tight, holes); bad += not ok
    print("ok  " if ok else "FAIL", t, "" if ok else str(got)[:1500], r.get("seconds"), flush=True)
# The model's file must not get credit for our kit, or replace a lemma in it, by using the same name.
TASK = "abbrev In := Nat\nabbrev Out := Nat\ndef valid (x : In) : Bool := true\n"
BODY = """def impl (x : In) : Out := x
def Spec (x : In) (y : Out) : Prop := y = x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem Kit.by_meets : 1 + 1 = 2 := rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ _ => (fun _ => rfl) Kit.by_meets
"""
TIGHT = "import Model\nimport Kit\ntheorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun _ _ _ h => h\n"
for name, files, fine in [
    ("own-Kit-name", {"Model.lean": "import Task\n" + BODY}, lambda r: r["ok"] and r["meets"]["proved"] and r["meets"]["kit"] == []),
    ("pasted-Kit-in-Airtight", {"Model.lean": "import Task\n" + BODY.replace("Kit.by_meets", "two"), "Airtight.lean": "import Model\nnamespace Kit\ntheorem same {x y : Nat} (h : y = x) : y = x := h\nend Kit\n" + TIGHT.split("\n", 2)[2].replace("=> h", "=> Kit.same h")},
     lambda r: r["ok"] and r["airtight"]["proved"] and r["airtight"]["kit"] == []),
    ("own-Kit-name-with-import", {"Model.lean": "import Task\nimport Kit\n" + BODY}, lambda r: not r["ok"]),
    ("own-Kit-name-then-import", {"Model.lean": "import Task\n" + BODY, "Airtight.lean": TIGHT}, lambda r: not r["ok"] or not r["airtight"]["proved"])]:
    d = judge.workdir({"Task.lean": TASK, **files}); r = judge.check(d, []); ok = bool(fine(r)); bad += not ok
    print("ok  " if ok else "FAIL", name, (r.get("errors") or [{"text": r.get("meets")}])[0]["text"] if ok else str(r)[:1500], flush=True)
sys.exit(bad)
