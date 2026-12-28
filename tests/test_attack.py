"""python3 tests/test_attack.py     The parts that need no Lean and no key, then real runs if `lean` is there."""
import contextlib, io, os, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from proved_wrong import attack as A

HEAD = "abbrev In := Nat × Nat\nabbrev Out := Option (List Nat)\n"
BODY = """def impl (x : In) : Out := if x.2 = 0 then none else some (x.1 :: List.replicate (x.2 - 1) 0)
def Spec (x : In) (y : Out) : Prop := match y with
  | none => x.2 = 0
  | some s => s.length = x.2 ∧ s.sum = x.1 ∧ x.2 ≠ 0
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; split <;> infer_instance
"""
types, valid, names, helpers = A.shape(HEAD + BODY)
assert types == [("Prod", ("Nat",), ("Nat",)), ("Option", ("List", ("Nat",)))] and not valid and not names, types
for bad, word in [(HEAD, "`impl`"), (HEAD + "-- def impl\n" + BODY.replace("def impl", "def other"), "`impl`"), (HEAD.replace("Nat × Nat", "Float") + BODY, "`In`")]:
    try: A.shape(bad); assert False, "accepted a file it can't use"
    except A.Stop as e: assert word in str(e), e
print("ok   reads the file's shape")

# The model can only suggest values. Anything that isn't a value of the right type is dropped, so no text of its own reaches Lean.
class Fake:
    @staticmethod
    def chat(model, messages, **k):
        Fake.sent = messages[0]["content"]
        return {"cost": 0.01, "text": 'Here you go:\n```\n{"x": [3, 2], "y": {"some": [3, 0]}}\n{"x": "0) := by sorry", "y": null}\n{"x": [1, 1], "y": {"some": ["1] := sorry"]}}\n{"x": [-1, 2], "y": null}\n[1, 2]\nNONE'}
import proved_wrong
proved_wrong.nebius = sys.modules["proved_wrong.nebius"] = Fake
pairs, cost = A.ask_model("m", 0.05, HEAD + BODY, *types, [([1, 1], {"some": [1]})], lambda *a: None)
assert pairs == [([3, 2], {"some": [3, 0]})] and cost == 0.01, pairs
assert BODY in Fake.sent and '{"x":[1,1],"y":{"some":[1]}}' in Fake.sent
print("ok   keeps only values from the model's reply")

# elan without a default version: the file isn't to blame.
find = A.find_lean; A.find_lean = lambda folder: (["sh", "-c", "echo 'error: no default toolchain configured' >&2; exit 1"], folder)
with tempfile.TemporaryDirectory() as d:
    open(d + "/S.lean", "w").write(HEAD + BODY)
    try: A.attack(d + "/S.lean"); assert False, "went on without Lean"
    except A.Stop as e: assert str(e).startswith("Lean stopped before it could check this file. It said:\nerror: no default toolchain configured\n") and "lean-toolchain" in str(e), e
A.find_lean = find
print("ok   doesn't blame the file when Lean can't start")

if not shutil.which("lean") or subprocess.run(["lean", "--version"], capture_output=True, cwd=tempfile.gettempdir()).returncode: print("skip the real runs: there is no `lean` that starts here"); sys.exit(0)
with tempfile.TemporaryDirectory() as d:
    def run(text):
        open(d + "/S.lean", "w").write(text); return A.attack(d + "/S.lean", say=lambda *a: None)
    r = run(HEAD + BODY); assert r["lines"] and all("Spec" in l and "≠ impl" in l for l in r["lines"]), r
    print("ok   finds other answers:", r["lines"][0])
    one = "abbrev In := Nat\nabbrev Out := Nat\ndef impl (x : In) : Out := x + x\ndef Spec (x : In) (y : Out) : Prop := y = 2 * x\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n"
    r = run(one); assert not r["found"] and r["judged"] > 20 and r["proof"], r
    print("ok   proves that one answer is left:", r["proof"].splitlines()[-1].strip())
    slow = "abbrev In := Nat\nabbrev Out := Nat\ndef impl (x : In) : Out := x\ndef Spec (x : In) (y : Out) : Prop := x ≤ y\ndef slow : Nat → Nat → Bool\n  | 0, _ => true\n  | n + 1, k => slow n k && slow n (k + 1)\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) :=\n  if h : x ≤ y ∧ slow (if y = 3 then 60 else 1) 0 = true then .isTrue h.1 else if h' : x ≤ y then .isTrue h' else .isFalse h'\n"
    t = time.time(); r = run(slow); assert r["lines"] and r["hung"] and time.time() - t < A.TOTAL, r
    print("ok   a Spec that never finishes on some answers:", r["lines"][0], f"({time.time() - t:.0f} s)")
    r = run('abbrev In := Nat\nabbrev Out := String\ndef impl (x : In) : Out := "a\\u2028b".push (Char.ofNat (97 + x))\ndef Spec (x : In) (y : Out) : Prop := y.length = (impl x).length\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n')
    assert r["lines"] and all(f["right"].startswith("a\u2028b") for f in r["found"]), r
    print("ok   an answer with a line separator in it")
    # Files with a hole in them. Lean only warns at the `sorry` itself, so each of these would pass if we looked at errors alone.
    two = "abbrev In := Nat\nabbrev Out := Nat\ndef impl (x : In) : Out := x + x\n"
    loose = two + "def Spec (x : In) (y : Out) : Prop := y = 2 * x ∨ (x = 97 ∧ y = 5)\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n"
    for name, lemma in [("a lemma that is still `sorry`", "theorem"), ("a wrong axiom", "axiom")]:
        r = run(loose + f"@[simp] {lemma} wish (x y : Nat) : (y = 2 * x ∨ (x = 97 ∧ y = 5)) ↔ y = x + x" + " := sorry\n" * (lemma == "theorem"))
        assert not r["found"] and r["proof"] is None and r["unfinished"], r
        print("ok   no proof from", name)
    r = run(two + "def Spec (x : In) (y : Out) : Prop := y = 2 * x\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := .isTrue sorry\n")
    assert r["found"] and not r["lines"] and r["unfinished"], r
    print("ok   no wrong answer from a Decidable instance that is still `sorry`")
    # A broken Spec: it leaves one answer at most, because it refuses the right one.
    plus = "abbrev In := Nat\nabbrev Out := Nat\ndef impl (x : In) : Out := x + 1\ndef Spec (x : In) (y : Out) : Prop := y = x + 1 ∧ %s\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n"
    r = run(plus % "x ≠ 3"); assert r["refused"] == [3] and r["own_lines"] == ["example : ¬ Spec 3 (impl 3) := by decide"] and not r["lines"], r
    r = run(plus % "y ≠ x + 1"); assert len(r["refused"]) == r["own"] and r["own_lines"], r
    r = run(plus % "True"); assert not r["refused"] and r["proof"], r
    print("ok   says when Spec refuses impl's own answer")
    r = run("abbrev In := Nat\nabbrev Out := Nat\ndef valid (x : In) : Bool := x < 3\ndef impl (x : In) : Out := x\ndef Spec (x : In) (y : Out) : Prop := x < 3 → y = x\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n")
    assert not r["found"], r["found"][:2]
    print("ok   leaves out inputs that `valid` refuses")
    for v, said in ("", "for any input."), ("def valid (x : In) : Bool := x < 3\n", "for any valid input."):
        open(d + "/S.lean", "w").write(two.replace("def impl", v + "def impl") + "def Spec (x : In) (y : Out) : Prop := y = 2 * x\ninstance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = A.main([d + "/S.lean"])
        assert code == 0 and "No other answer passes, " + said in out.getvalue(), out.getvalue()
    print("ok   says it when the proof is only for inputs that `valid` allows")
