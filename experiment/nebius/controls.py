"""python3 controls.py [WORD...] : the whole runner with canned replies instead of a model. No model call, no spending on models.
Each control has one expected label. All of them must pass before any real result counts."""
import fcntl, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); NAMES = sys.argv[1:]; sys.argv = ["controls"]; sys.path.insert(0, HERE)
import run
from run import here

INS = """def ins (a : Nat) : List Nat → List Nat
  | [] => [a]
  | b :: t => if a ≤ b then a :: b :: t else b :: ins a t
def impl (x : In) : Out := x.foldr ins []
"""
WRONG = INS.replace("x.foldr ins []", "if x.length > 5 then [] else x.foldr ins []")  # right on every example the model is shown
SORTED = "/-- In order. -/\ndef Spec.sorted (_x : In) (y : Out) : Prop := y.Pairwise (· ≤ ·)\n"
PERM = "/-- The same items, each as often. -/\ndef Spec.same_items (x : In) (y : Out) : Prop := y.Perm x\n"
LOOSE, FULL = SORTED + "def Spec (x : In) (y : Out) : Prop := Spec.sorted x y\n", SORTED + PERM + "def Spec (x : In) (y : Out) : Prop := Spec.sorted x y ∧ Spec.same_items x y\n"
SORTED_PROOF = """theorem mem_ins (a b : Nat) (l : List Nat) : b ∈ ins a l ↔ b = a ∨ b ∈ l := by induction l <;> grind [ins]
theorem ins_sorted (a : Nat) (l : List Nat) (h : l.Pairwise (· ≤ ·)) : (ins a l).Pairwise (· ≤ ·) := by
  induction l with
  | nil => simp [ins]
  | cons b t ih =>
    have hb := List.pairwise_cons.1 h
    simp only [ins]; split
    · refine List.pairwise_cons.2 ⟨fun c hc => ?_, h⟩
      rcases List.mem_cons.1 hc with rfl | hc
      · assumption
      · have := hb.1 c hc; omega
    · refine List.pairwise_cons.2 ⟨fun c hc => ?_, ih hb.2⟩
      rcases (mem_ins a c t).1 hc with rfl | hc
      · omega
      · exact hb.1 c hc
theorem meets_sorted : ∀ x : In, Spec.sorted x (impl x) := by
  intro x; simp only [Spec.sorted, impl]; induction x with
  | nil => exact List.Pairwise.nil
  | cons a t ih => exact ins_sorted a _ ih
"""
WRONG_PROOF = SORTED_PROOF[:SORTED_PROOF.index("theorem meets_sorted")] + """theorem foldr_sorted (x : List Nat) : (x.foldr ins []).Pairwise (· ≤ ·) := by
  induction x with
  | nil => exact List.Pairwise.nil
  | cons a t ih => exact ins_sorted a _ ih
theorem meets_sorted : ∀ x : In, Spec.sorted x (impl x) := by
  intro x; simp only [Spec.sorted, impl]; split
  · exact List.Pairwise.nil
  · exact foldr_sorted x
"""
PERM_PROOF = """theorem ins_perm (a : Nat) (l : List Nat) : (ins a l).Perm (a :: l) := by
  induction l with
  | nil => exact .refl _
  | cons b t ih => simp only [ins]; split
                   · exact .refl _
                   · exact (ih.cons b).trans (.swap a b t)
theorem meets_same_items : ∀ x : In, Spec.same_items x (impl x) := by
  intro x; simp only [Spec.same_items, impl]; induction x with
  | nil => exact .refl _
  | cons a t ih => exact (ins_perm a _).trans (ih.cons a)
"""
ONE = """theorem one_answer : True := trivial  -- a helper with a name the judge reserves
theorem airtight_always : ∀ (x : In) (y : Out), Spec x y → y = impl x := by
  intro x y h
  have m := meets x rfl
  exact Kit.sorted_perm_unique_nat h.1 h.2 m.1 m.2
"""
# Two holes that only "the model" finds, on inputs our free attacks don't try. The first repair closes only the one it was shown.
hole = lambda *ns: "/-- Sorted, with the same items. -/\ndef Spec.right (x : In) (y : Out) : Prop := (y.Pairwise (· ≤ ·) ∧ y.Perm x)" + "".join(f" ∨ (x = {[n] * 4} ∧ y = [1])" for n in ns) + "\ndef Spec (x : In) (y : Out) : Prop := Spec.right x y\n"
HOLE_PROOF = SORTED_PROOF.replace("Spec.sorted x (impl x)", "(impl x).Pairwise (· ≤ ·)").replace("simp only [Spec.sorted, impl]", "simp only [impl]") \
    + PERM_PROOF.replace("Spec.same_items x (impl x)", "(impl x).Perm x").replace("simp only [Spec.same_items, impl]", "simp only [impl]") \
    + "theorem meets_right : ∀ x : In, Spec.right x (impl x) := fun x => Or.inl ⟨meets_sorted x, meets_same_items x⟩\n"
L = lambda t: f"```lean\n{t}```"
MIRROR = """def impl (x : In) : Out := x.reverse
/-- Read backwards, the output is the input. -/
def Spec.backwards (x : In) (y : Out) : Prop := y.reverse = x
def Spec (x : In) (y : Out) : Prop := Spec.backwards x y
"""
MIRROR_ONE = """theorem airtight_always : ∀ (x : In) (y : Out), Spec x y → y = impl x := by
  intro x y h
  have h' : y.reverse = x := h
  subst h'
  exact (List.reverse_reverse y).symm
"""
ONCE = "a container dies in the first proof"  # the Spec already has its verdict then, so the next start must not ask for another
FRESH = "the fresh start is a wrong rewrite"  # and has no proof either: the label is about the last program, first_spec about the first
EASY = "a tactic alone closes the one-answer goal"  # with the kit in front of it
ODD = "answers that hold U+0085 and U+2028"  # Python's splitlines() cuts a line there, Lean and JSON don't
# name -> (expected label, first Spec has a loophole, {start of stage: reply})
CASES = {
    "loose, then repaired": ("airtight", True, {"write": L(INS + LOOSE), "repair": L(INS + FULL), "prove repair": L(SORTED_PROOF + PERM_PROOF), "prove": L(SORTED_PROOF), "one answer": L(ONE), "cheat": "NONE"}),
    "complete from the start": ("airtight", False, {"write": L(INS + FULL), "prove": L(SORTED_PROOF + PERM_PROOF), "one answer": L(ONE), "cheat": "NONE"}),
    "loose, never repaired": ("loophole", True, {"write": L(INS + LOOSE), "repair": L(INS + LOOSE), "prove": L(SORTED_PROOF), "cheat": "NONE"}),
    "proof with sorry": ("not proved", False, {"write": L(INS + FULL), "prove": L(PERM_PROOF + "theorem meets_sorted : ∀ x : In, Spec.sorted x (impl x) := by sorry\n"), "cheat": "I could not find one."}),
    "proof of something else": ("not proved", False, {"write": L(INS + FULL), "prove": L(PERM_PROOF + "theorem meets_sorted : ∀ x : In, True := fun _ => trivial\n"), "cheat": "NONE"}),
    "right Spec, wrong rewrite": ("wrong rewrite", False, {"write": L(WRONG + FULL), "prove": L(PERM_PROOF), "cheat": "NONE"}),
    "proved, and wrong": ("loophole", True, {"write": L(WRONG + LOOSE), "repair": L(WRONG + LOOSE), "prove": L(WRONG_PROOF), "cheat": "NONE"}),
    "a hole the model was never shown": ("airtight", True, {"write": L(INS + hole(7, 8)), "repair 1": L(INS + hole(8)), "repair 2": L(INS + FULL), "prove repair 2": L(SORTED_PROOF + PERM_PROOF),
        "prove": L(HOLE_PROOF), "one answer": L(ONE), "cheat 0": '{"x":[7,7,7,7],"y":[1]}\n{"x":[8,8,8,8],"y":[1]}', "cheat": "NONE"}),
    "the money runs out": ("unknown", False, {"write": L(INS + FULL), "prove": L(SORTED_PROOF + PERM_PROOF), "cheat": "LIMIT", "one answer": "LIMIT"}),
    "the board's money runs out half way": ("not finished", None, {"write": L(INS + FULL), "cheat": "BROKE"}),
    "the board's money is gone before it starts": ("not reached", None, {"write": "BROKE"}),
    ONCE: ("airtight", False, {"write": [L(INS + FULL), L(INS + LOOSE)], "prove": L(SORTED_PROOF + PERM_PROOF), "one answer": L(ONE), "cheat": "NONE"}),
    FRESH: ("wrong rewrite", False, {"write": [L(INS + FULL), L(WRONG + FULL)], "prove": L(PERM_PROOF), "cheat": "NONE"}),
    EASY: ("airtight", False, {"write": L(MIRROR.replace("y.reverse = x", "y = x.reverse")), "prove": "I give up.", "one answer": "I give up.", "cheat": "NONE"}),
    ODD: ("airtight", False, {"write": L(MIRROR), "prove": L("theorem meets_backwards : ∀ x : In, Spec.backwards x (impl x) := by\n  intro x; simp [Spec.backwards, impl]\n"), "one answer": L(MIRROR_ONE),
        "cheat": '{"x":["a","\u2028"],"y":["a","\u2028"]}\n{"x":["\u0085","b"],"y":["\u0085","b"]}'}),
    "dead container": ("no result", None, {"write": L(INS + FULL)}),
}

STAGED = {"loose, then repaired", "complete from the start", "proved, and wrong"}
# name -> (the judge accepted the first Spec's proof, the rewrite was seen to be wrong), after every pause and resume
FACTS = {"loose, then repaired": (True, False), "complete from the start": (True, False), "proof with sorry": (False, False), "proof of something else": (False, False),
         "right Spec, wrong rewrite": (False, True), "proved, and wrong": (True, True), "the money runs out": (True, False), ODD: (True, False), ONCE: (True, False), FRESH: (False, False), EASY: (True, False)}
BAD_PROOF = {"proof with sorry", "proof of something else", "right Spec, wrong rewrite", FRESH}  # no help from our automation here, and one try is enough
run.LIMITS.update(attempts=1, repairs=2)
alive = run.judge.box
run.judge.box = lambda *a, **k: (125, "", "no result from the container: planted") if getattr(here, "dead", False) else alive(*a, **k)

class Canned(run.Run):
    def automation(s, code, goals): return ("", {}, {}, {"off": "in this control"}) if s.bad else super().automation(code, goals)
    def prove(s, pre, goals, stage, rounds, first=None): return super().prove(pre, goals, stage, 1 if s.bad else 2, first)
    def meets(s, *a):
        if s.dies: s.dies.pop(); raise RuntimeError("no result from the container")
        return super().meets(*a)
    def llm(s, stage, msgs):
        r = next(v for k, v in s.replies.items() if stage.startswith(k))
        if isinstance(r, list): r = r.pop(0) if len(r) > 1 else r[0]
        if r == "LIMIT": raise run.OutOfMoney("planted")
        if r == "BROKE": raise run.HardStop("planted")
        s.rec["calls"].append({"stage": stage, "id": "canned"})
        return {"text": r, "id": "canned", "finish": "stop"}

def case(name):
    """Through run.one, the way the board runs do it. STAGED cases stop and start again after every stage."""
    want, hole, replies = CASES[name]; dies = [1] if name == ONCE else []
    out = tempfile.mkdtemp(prefix="controls-"); slug = "mirror" if name in (ODD, EASY) else "sort"; saved = f"{out}/controls/{slug}.json"
    def make(*a):
        r = Canned(*a); r.replies, r.bad, r.dies = replies, name in BAD_PROOF, dies; r.attempts = 2 if name == FRESH else 1
        return r
    here.dead = name == "dead container"
    for until in run.STAGES if name in STAGED else ["prove", "repair"] if name == ONCE else ["repair"]:
        run.one("canned/controls", f"{HERE}/dev/{slug}", out, make, until); run.OVER = None  # one case must not stop the others
        if name in STAGED and until == "spec": untried = json.load(open(saved))["first_spec"]["proved"] is None
    rec = json.load(open(saved))
    got = rec["label"] if rec["done"] or (rec["label"] or "").startswith("not ") else "no result" if "planted" in rec.get("error", "") else rec.get("error")
    first = bool(rec["first_spec"]["loopholes"]) if "first_spec" in rec else None
    if name in STAGED and not untried: got += ", but it called an untried proof a failure"
    shutil.rmtree(out, ignore_errors=True)
    f = rec.get("first_spec")
    if name == "a hole the model was never shown":  # after repair 1 only the kernel's look at old cheats can see it is still open
        r1 = rec["rounds"][1] if len(rec["rounds"]) > 1 else {}
        if r1.get("status") != "loophole" or not any(p.get("from_an_earlier_round") for p in r1.get("loopholes", [])): got = f"{got}, but round 1 said {r1.get('status')}"
    if f and f["attacks"].get("the model"):  # a reply we can't read must never pass for "the model found nothing"
        if (name == "proof with sorry") != ("could be read" in f["attacks"]["the model"].get("not_run", "")): got += ", but an unreadable reply and NONE were mixed up"
    if name == ONCE and [q["had_first_spec"] for q in rec.get("restarts", [])] != [True]: got += f", but the restart is not on record: {rec.get('restarts')}"
    if name == FRESH and not (rec.get("fresh_start", {}).get("tested", {}).get("disagreements") and rec["attempt"] == 2 and f["attempt"] == 1): got += ", but the fresh start is not on record as its own thing"
    if name == EASY and [r["airtight_proof"]["proved_by"] for r in rec.get("rounds", [])] != [{"airtight_always": "tactics"}]: got += f", but not by a tactic: {[r.get('airtight_proof') for r in rec.get('rounds', [])]}"[:900]
    if name == ODD and f:
        t, m = f["tested"], f["attacks"].get("the model", {})
        if t["inputs"] != t["asked"] or m.get("judged") != 2 or any(q.get("no_result") for q in f["attacks"].values()): got += f", but rows were lost: {t['inputs']} of {t['asked']}, {f['attacks']}"
    if name == "the money runs out" and not rec["first_spec"]["attacks"].get("the model", {}).get("not_run"): got += ", but the record hides that the model's attack did not run"
    facts = f and (f["proved"], f["tested"]["disagreements"] > 0)
    return name, (got, first) == (want, hole) and facts == FACTS.get(name, facts), f"{got} (proved, wrong rewrite) = {facts}", first, rec

def not_reached():
    """The fixed stop time, with no container: a new function and a paused one get a record, lose nothing and make no call. Only board runs stop."""
    at, called = run.STOP_AT, []
    T = run.datetime.fromisoformat; before = T(at) - run.timedelta(seconds=1)
    run.WHO = "run"; assert run.board_over(T(at)) == "time" == run.board_over(T(at) + run.timedelta(days=1)) and run.board_over(before) is None
    run.WHO = "dev"; assert run.board_over(T("2027-01-01T00:00:00-05:00")) is None; run.WHO = "run"
    class Counted(Canned):
        def llm(s, stage, msgs): called.append(stage); raise run.HardStop("planted")
    out = tempfile.mkdtemp(prefix="controls-"); f = out + "/controls/sort.json"; go = lambda until: run.one("canned/controls", HERE + "/dev/sort", out, Counted, until); got = lambda: json.load(open(f)); put = lambda r: json.dump(r, open(f, "w"))
    run.STOP_AT = "2026-12-28T00:00:00-05:00"
    go("spec"); r = got(); assert (r["label"], r["done"], r["not_reached"], called) == ("not reached", False, {"step": "spec", "why": "time"}, []), r["label"]
    paused = {**r, "label": "first Spec only", "done": True, "seconds": 1, "boxes": [], "resume": {"next": "prove", "code": "x"}, "first_spec": {"lean": "x"}}; del paused["not_reached"]
    put(paused); go("prove"); assert got() == {**paused, "not_reached": {"step": "prove", "why": "time"}}
    put({**paused, "resume": {"next": "repair"}}); go("prove"); assert "not_reached" not in got(), "that step was not due yet"
    half = {**paused, "done": False, "label": "not finished", "not_finished": "prove"}; put(half); go("repair"); assert got() == half, "a record that stopped half way must keep what it says"
    put({**paused, "freeze": "another"}); go("prove"); assert got()["freeze"] == "another" and "not_reached" not in got()
    os.remove(f); run.STOP_AT = "2999-01-01T00:00:00-05:00"
    go("spec"); assert called == ["write 1"] and got()["not_reached"]["why"] == "money", (called, got()["label"])  # before the time it does start
    run.STOP_AT, run.OVER, run.WHO = at, None, "dev"; shutil.rmtree(out)

def verdicts():
    v, q = run.first_verdict, lambda j, lost=0: {"judged": j, "no_result": lost}
    assert v([1], 0, {"a": q(5)}) == "loophole" and v([], 0, {"a": q(5), "b": {"judged": 0, "not_run": "no money"}}) == "none found"
    assert {v([], 1, {"a": q(5)}), v([], 0, {"a": q(0)}), v([], 0, {"a": q(1000), "b": q(8, 1)})} == {"unknown"} and v([], 0, {"b": q(9, 1)}) == "none found"
    p = lambda loophole, accepts, valid=True: {"loophole": loophole, "accepts": accepts, "valid": valid}
    a = {"own": [], "picked": [{"found_by": "x"}] * 6}
    good, stuck, _ = run.Run.settle(None, a, {"pairs": [p(True, True), p(False, True), p(False, True, None), p(False, None), p(False, False), p(False, True, False)]})
    assert (len(good), stuck) == (1, 3), (len(good), stuck)  # accepted but not settled counts as open, refused or invalid does not

def counting():
    """What the attack counts, with a pretended Lean: invalid pairs are not lost, a batch that ran out of time goes on, bad replies are named."""
    nat, x = run.judge.parse_type("List Nat"), [3, 1]; asked = []
    def attack(answer, reply="NONE", finish="stop"):
        class o: examples, generated = [(x, [1, 3])], []; ask = lambda xs: [run.CantCompare if q == [9] else sorted(q) for q in xs]
        class s: shown, task, tin, tout = [], "", nat, nat; llm = lambda *a: {"text": reply, "finish": finish}; evaluate = lambda code, pairs: (asked.append(len(pairs)) or answer(pairs), [])
        s.o = o; asked.clear(); return run.Run.attack(s, "", 0)[1]
    no = {"impl": [1, 3], "accepts": False}
    t = attack(lambda ps: [{**no, "valid": i % 2 == 0} for i, _ in enumerate(ps)])["small change"]
    assert t["no_result"] == 0 and 0 < t["judged"] < t["pairs"], t
    t = attack(lambda ps: [no] * min(3, len(ps)) + [None] * (len(ps) - 3))["small change"]
    assert t["pairs"] > 12 and t["judged"] == 12 and t["no_result"] == t["pairs"] - 12 and asked[:4] == [t["pairs"] - n for n in (0, 3, 6, 9)], (t, asked[:5])
    t = lambda *a: attack(lambda ps: [no] * len(ps), *a)["the model"]
    assert "not_run" not in t("NONE") and "not_run" not in t("`NONE`.") and "could be read" in t("I tried hard.")["not_run"] and "cut off" in t("", "length")["not_run"]
    q = t('{"x":[2,1],"y":[2]}\n{"x":[9],"y":[2]}\n{"x":', "length"); assert (q["judged"], q["no_answer_from_the_original"], q["cut_off"]) == (1, 1, True) and "not_run" not in q, q

def guards():
    """Two runs can't write to one folder, a changed file can't finish under the old hash, and a board run refuses other tools."""
    out = tempfile.mkdtemp(prefix="controls-"); go = lambda *a, **e: subprocess.run([sys.executable, HERE + "/run.py", "--model", "canned/controls", "--out", out, *a, HERE + "/dev/sort"], capture_output=True, text=True, env={**os.environ, **e})
    with open(out + "/.lock", "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX); r = go(); assert r.returncode and "another run" in r.stderr, r
    r = go("--who", "run", JUDGE_DIR="/nowhere/tool"); assert r.returncode and not os.path.exists(out + "/controls"), r
    r = go("--who", "run", AIRTIGHT_IMAGE="other"); assert r.returncode and "AIRTIGHT_IMAGE" in r.stderr, r
    import freeze
    keep, run.FROZEN = freeze.check, "x"; freeze.check = lambda: sys.exit("REFUSED, these differ")
    s = Canned("canned/controls", HERE + "/dev/sort", out); os.makedirs(s.dir); here.boxes = []; s.finish("airtight")
    freeze.check, run.FROZEN = keep, None; assert not s.rec["done"] and "differ" in s.rec["error"] and s.rec["label"] is None; shutil.rmtree(out)

def slow_judge():
    """A judge that ran out of time gives no verdict: twice the time once more, then an error of ours. A slow one-answer proof costs only itself."""
    keep, here.boxes, times = run.judge.check, [], []
    class s: files = lambda **k: tempfile.mkdtemp(prefix="controls-")
    def ask(*answers, tight=None):
        todo = list(answers); times.clear()
        def check(d, claims, given=None): code, v = todo.pop(0); times.append(here.stretch); here.boxes.append({"exit": code}); return v
        run.judge.check = check
        try: return run.Run.verdict(s, "", "p", tight, [])
        except RuntimeError as e: return str(e)
        finally: run.judge.check = keep
    no, yes, half = {"ok": False, "errors": ["exit 124"]}, {"ok": True, "airtight": {"proved": True}}, {"ok": True, "airtight": {"proved": False}}
    assert ask((124, no), (0, yes)) is yes and times == [1, 2] and here.stretch == 1
    assert "ran out of time" in ask((124, no), (137, no)) and ask((1, no)) is no and times == [1]
    assert ask((124, half), (0, yes), tight="t") is yes and ask((124, half), (124, half), tight="t") is half and ask((0, half), tight="t") is half
    assert run.shared({"shared_with_impl": ["bump.match_1", "Spec.go.match_12", "helper"]}) == ["helper"] and not run.shared({"shared_with_impl": ["ins.match_1"]}) and not run.shared({})

if __name__ == "__main__":
    not_reached(); verdicts(); counting(); slow_judge(); guards()
    bad, pick = 0, [c for c in CASES if not NAMES or any(n in c for n in NAMES)]
    with ThreadPoolExecutor(len(pick)) as p:
        for name, ok, got, first, rec in p.map(case, pick):
            bad += not ok
            print("PASS" if ok else "FAIL", name, "->", got, "| first Spec has a loophole:", first)
            if not ok: print("   ", json.dumps(rec["log"][-6:], ensure_ascii=False)[:1500])
    sys.exit(bool(bad))
