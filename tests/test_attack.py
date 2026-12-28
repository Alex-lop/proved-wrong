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

# Ordinary theorems: what they say about `f x` becomes the Spec.
def read(text, about=None, **types):
    r = (A.theorems.read(A.theorems.plain(text), types, about) or [None])[0]
    return r and ([p["name"] for p in r["parts"]], A.theorems.form(r, r["parts"], set()))
used, text = read("""/- theorem no (n : Nat) : clamp n 0 = 7 -/
theorem clamp_zero : clamp 5 0 = 0 := by decide
theorem clamp_le : ∀ (n hi : Nat), clamp n hi ≤ hi := by omega
theorem clamp_id (n hi : Nat) (h : n ≤ hi) : clamp n hi = n := by omega
theorem clamp_comm (a b : Nat) : clamp a b = clamp b a := sorry
""", clamp="Nat → Nat → Nat")
assert used == ["clamp_zero", "clamp_le", "clamp_id"] and "fun (n, hi) y => (n ≤ hi) → y = n\n" in text and "(b0 = 5) → (b1 = 0) → y = 0\n" in text and "def valid" not in text, text
two = "abbrev Cents := Nat\ntheorem t {α : Type} [LE α] (y : List α) (h : y ≠ []) : (f y).length = y.length := sorry\ntheorem g_le (n : Cents) : g n ≤ n := sorry"
used, text = read(two, "f", f="{α : Type} → [LE α] → List α → List α", g="Cents → Cents")
assert used == ["t"] and "abbrev In := List Nat\n" in text and "fun y out => (y ≠ []) → out.length = y.length\n" in text and "def valid" in text, text
used, text = read(two, f="{α : Type} → [LE α] → List α → List α", g="Cents → Cents"); assert used == ["g_le"] and "abbrev In := Nat\n" in text, text
assert read("def f (n : Nat) := n", f="Nat → Nat") is None
sort = "def place (a : Nat) (l : List Nat) := l\ndef step (l : List Nat) := place 0 l\ndef isort (l : List Nat) := step l\ntheorem p1 (a : Nat) (l : List Nat) : (place a l).length = 1 := sorry\ntheorem p2 (a : Nat) (l : List Nat) : place a l = l := sorry\ntheorem i (l : List Nat) : isort l = l := sorry"
assert read(sort, place="Nat → List Nat → List Nat", isort="List Nat → List Nat")[0] == ["i"]         # not the helper, though it has more theorems
print("ok   reads ordinary theorems as a Spec")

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
    # The same with ordinary theorems. What we print has to compile under the file.
    sort = "def ins (a : Nat) : List Nat → List Nat\n  | [] => [a]\n  | b :: bs => if a ≤ b then a :: b :: bs else b :: ins a bs\ndef isort (xs : List Nat) : List Nat := xs.foldr ins []\n"
    up = sort + "theorem isort_sorted (xs : List Nat) : (isort xs).Pairwise (· ≤ ·) := by sorry\n"
    perm = "theorem isort_perm (xs : List Nat) : (isort xs).Perm xs := by sorry\n"
    own = "inductive Up : List Nat → Prop\n  | nil : Up []\n  | one a : Up [a]\n  | cons a b l : a ≤ b → Up (b :: l) → Up (a :: b :: l)\n" + sort + "theorem isort_up (xs : List Nat) : Up (isort xs) := by sorry\n"
    index = sort + "def Up (l : List Nat) : Prop := ∀ i j, i < j → j < l.length → l[i]! ≤ l[j]!\ntheorem isort_up (xs : List Nat) : Up (isort xs) ∧ (isort xs).length = xs.length := by sorry\n"
    for name, text, lines, left in [
        ("sorted, but nothing says it's the same items", up, True, []), ("sorted and the same items", up + perm, False, []),
        ("one that compares two results is named, not used", up + "theorem again (xs : List Nat) : isort (isort xs) = isort xs := by sorry\n", True, ["again"]),
        ("notation for the function doesn't hide a theorem", up + "notation \"⟪\" l \"⟫\" => isort l\ntheorem hidden (xs : List Nat) : (⟪xs⟫).Perm xs := by sorry\n", True, ["hidden"]),
        ("a hidden hypothesis: that theorem isn't used", up + "variable (xs : List Nat) (h : xs = [7])\ninclude h in\ntheorem seven : isort xs = [7] := by subst h; rfl\n", True, ["seven"]),
        ("the same name in a namespace, and an axiom", up + "axiom isort_len (xs : List Nat) : (isort xs).length = xs.length\nnamespace B\ntheorem isort_sorted (xs : List Nat) : ∀ a ∈ isort xs, a ∈ xs := by sorry\nend B\n", True, ["isort_len"]),
        ("a definition that hides the function, two steps deep", up + "def same (xs : List Nat) : Bool := (isort xs).length == xs.length\ndef Good (xs : List Nat) : Prop := same xs = true\ntheorem isort_good (xs : List Nat) (h : Good xs) : (isort xs).length = xs.length := by sorry\ntheorem good (xs : List Nat) : Good xs := by sorry\n", True, ["isort_good", "good"]),
        ("two functions in one `mutual` block", "mutual\ndef ev : Nat → Bool\n  | 0 => true\n  | n + 1 => od n\ndef od : Nat → Bool\n  | 0 => false\n  | n + 1 => ev n\nend\ntheorem od_zero (n : Nat) (h : n = 0) : od n = false := by sorry\ntheorem od_not (n : Nat) : od n = !ev n := by sorry\ntheorem od_or (n : Nat) (h : n % 2 = 1) : od n = true := by sorry\n", None, ["od_not"]),
        ("a `partial` function that hides it", up + "partial def twice (xs : List Nat) : List Nat := if xs.length > 9 then isort xs else twice (0 :: xs)\ntheorem isort_twice (xs : List Nat) : (isort xs).length = xs.length ∨ twice xs = [] := by sorry\n", True, ["isort_twice"]),
        ("strings, nested comments and an `open` in a section", "/- old /- one -/ theorem shout_no (s : List Char) : shout s = [] := by sorry -/\ndef shout (s : List Char) : List Char := s ++ ['!', '(']\nsection\nopen List\ntheorem shout_end (s : List Char) : (shout s).drop s.length = \"!(\".toList ∧ \"  --\".length = 4 := by sorry\ntheorem shout_pre (s : List Char) : s <+: shout s := by sorry\nend\n", False, []),
        ("a Greek letter that's a number", up + "theorem isort_greek (xs : List Nat) : ∀ δ < xs.length, δ < (isort xs).length := by sorry\n", True, []),
        ("a predicate of their own, only a definition", "def Post (a b r : Nat) : Prop := (b ≤ a → r = a - b) ∧ (a < b → 0 < r)\ndef diff (a b : Nat) : Nat := if a ≥ b then a - b else b - a\ntheorem diff_ok (a b : Nat) : Post a b (diff a b) := by sorry\n", True, []),
        ("`let`, `match`, an index and a theorem that can't be used", up + "theorem isort_let (xs : List Nat) :\n    let r := isort xs\n    r.length = xs.length := by sorry\ntheorem isort_match (xs : List Nat) : match isort xs with\n    | [] => xs = []\n    | a :: _ => a ∈ xs := by sorry\ntheorem isort_get (xs : List Nat) (i : Nat) (h : i < (isort xs).length) : (isort xs)[i] ∈ xs := by sorry\ntheorem mapped (xs : List (List Nat)) : (xs.map isort).length = xs.length := by simp\n", True, ["mapped"]),
        ("a name that sounds like one of Lean's own", up + "theorem isort.inj (xs : List Nat) : isort (isort xs) = isort xs := by sorry\n", True, ["isort.inj"]),
        ("`open … in theorem` on one line", up + "open List in theorem isort.inj (xs : List Nat) : isort xs ~ xs := by sorry\n", False, []),
        ("the same function with another order", "def top {α} [LE α] [DecidableRel (α := α) (· ≤ ·)] (a b : α) : α := if a ≤ b then b else a\ntheorem top_mem (a b : Nat) : top a b = a ∨ top a b = b := by sorry\nsection\ndef rev : LE Nat := ⟨fun a b => Nat.le b a⟩\ndef revDec : DecidableRel (α := Nat) (@LE.le Nat rev) := fun a b => Nat.decLe b a\nattribute [local instance] rev revDec\ntheorem top_rev (a b : Nat) (h : a = 1) (k : b = 2) : top a b = 1 := by subst h k; decide\nend\n", True, ["top_rev"]),
        ("an instance that the call doesn't take", 'def myLen {α : Type} (xs : List α) : Nat := xs.length\n\ntheorem myLen_le {α : Type} (xs : List α) : myLen xs ≤ xs.length := Nat.le_refl _\n\ntheorem myLen_ge {α : Type} [BEq α] (xs : List α) : xs.eraseDups.length ≤ myLen xs := sorry\n', True, ['myLen_ge']),
        ("a type of the theorem's own", 'def f (_n : Nat) : Nat := 0\n\ntheorem f_zero {α : Type} (h : α → False) (n : Nat) : f n = 0 := rfl\ntheorem f_le (n : Nat) : f n ≤ n := Nat.zero_le _\n', None, ['f_zero']),
        ('the function for Int, not for Nat', '/-- May we step below `x`? A stub for now: always yes. -/\ndef canGoBelow {α : Type} [Sub α] [OfNat α 1] [DecidableEq α] (_x : α) : Bool := true\n\ntheorem canGoBelow_int (x : Int) : canGoBelow x = true := rfl\ntheorem canGoBelow_nat (x : Nat) (h : 0 < x) : canGoBelow x = true := rfl\n', None, ['canGoBelow_int']),
        ('an input that is itself built with the function', '/-- A queue as a front list and a reversed back list. -/\nabbrev Queue := List Nat × List Nat\n\nnamespace Queue\n\ndef empty : Queue := ([], [])\n\n/-- Add `x` at the back. -/\ndef enqueue (x : Nat) (q : Queue) : Queue := (q.1, x :: q.2)\n\n/-- The jobs in the order they leave. -/\ndef toList (q : Queue) : List Nat := q.1 ++ q.2.reverse\n\n/-- A queue that already holds job 0. -/\ndef one : Queue := enqueue 0 empty\n\ntheorem toList_enqueue (x : Nat) (q : Queue) : toList (enqueue x q) = toList q ++ [x] := by\n  simp [toList, enqueue]\n\n/-- The second job goes behind the first. -/\ntheorem enqueue_one : enqueue 2 one = ([], [2, 0]) := rfl\n\nend Queue\n', True, ['Queue.enqueue_one']),
        ("an answer for one fixed input", up + "theorem isort_nil : isort [] = [] := rfl\n", True, []),
        ("a type variable, and `∀ a`", "variable {α : Type} [DecidableEq α]\ndef dedup (l : List α) : List α := l.eraseDups\ntheorem mem_dedup (a : α) (l : List α) : a ∈ dedup l ↔ a ∈ l := by sorry\n", True, []),
        ("`= some m` in a hypothesis", "def List.maxi (xs : List Nat) : Option Nat := xs.max?\ntheorem maxi_mem {xs : List Nat} {m : Nat} (h : xs.maxi = some m) : m ∈ xs := by sorry\n", True, []),
        ("a namespace, and a `valid` of their own", "namespace N\ndef rev (xs : List Nat) : List Nat := xs.reverse\ntheorem rev_length (xs : List Nat) (h : xs ≠ []) : (rev xs).length = xs.length := by simp [rev]\nend N\ndef valid (xs : List Nat) : Bool := xs.length < 2\n", True, []),
        ("an inductive predicate without a Decidable instance", own, True, []), ("the same with every answer ruled out", own + perm, False, []), ("sorted by index", index, True, [])]:
        r = run(text); assert lines in (None, bool(r["lines"])) and r["judged"] > (20 if lines is not None else 0) and not r["refused"] and r["read"]["left"] == left, (name, r["lines"], r["read"])
        assert name[:9] != "an answer" or not any(l.startswith("example : Spec [] ") for l in r["lines"]), r["lines"]
        open(d + "/P.lean", "w").write(text + r["read"]["text"] + "\n" + "\n".join(r["lines"])); p = subprocess.run(["lean", "-M", "3000", d + "/P.lean"], capture_output=True, text=True, cwd=d); assert p.returncode == 0, p.stdout
        print("ok   ordinary theorems:", name)
    for text, said in [("def half (n : Nat) : Nat := n / 2\nvariable (n : Nat) (h : 0 < n)\ninclude h in\ntheorem half_lt : half n < n := by unfold half; omega\n", "couldn't read `half_lt` for certain"),
                       ("structure P where\n  a : Nat\ndef f (p : P) : Nat := p.a\ntheorem t (p : P) : f p = p.a := rfl\n", "of the type `P`"), ("def f (n : Nat) : Nat := n\n", "no theorem here")]:
        try: run(text); assert False, "went on: " + said
        except A.Stop as e: assert said in str(e), e
    print("ok   stops when no theorem can be read for certain")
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
