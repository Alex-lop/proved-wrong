"""What Lean says about every reply that came with a proof.

    python3 experiment/recount/proofs.py              every test
    python3 experiment/recount/proofs.py bill-four    one test

Needs what recount.py needs. The prompt asked for a program, a spec, a `Decidable` instance for the spec, and
`theorem meets : ∀ x : In, Spec x (impl x)`. Lean carries on after an error, and a theorem that failed, or that uses something that
failed, rests on `sorryAx`. So we add two lines to each reply: one uses `meets` for exactly that statement, one prints its axioms.
  whole file      Lean reports no error at all
  only the proof  the theorem is proved with nothing but Lean's three standard axioms, and every error is inside the instance
  borderline      the theorem ends up proved in the same way, but Lean reports an error somewhere else. We don't count these.
For the bill, every program with an accepted proof also runs on 488 bills: 0 to 60 cents, 1 to 8 people.
proofs.json has the replies in each group. A single difference makes this fail."""
import collections, json, os, re, sys
from recount import HERE, KINDS, ROOT, block, lean, mend

STANDARD = {"propext", "Quot.sound", "Classical.choice"}
ASK = "\n\nexample : ∀ x : In, Spec x (impl x) := meets\n#print axioms meets\n"
EVEN = """

#eval "EVEN " ++ toString ((List.range 61).all fun c => (List.range 8).all fun k => match impl (c, k + 1) with
  | some l => l.length == k + 1 && l.sum == c && l.all fun a => a == c / (k + 1) || a == c / (k + 1) + 1
  | none => false)
"""
TOP = re.compile(r"(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|local|scoped|unsafe|partial)\s+)*(theorem|lemma|def|abbrev|instance|structure|inductive|namespace|section|end|open|example|set_option|variable|attribute)\b")
KEYS = ["whole file", "only the proof", "borderline"]

def judge(files, types):
    texts, got = {n: types + "\n\n" + c for n, c in files.items()}, {}
    for n, out in lean({n: t + ASK for n, t in texts.items()}).items():
        lines, errors = texts[n].split("\n"), [int(l) for l in re.findall(r"(?m)^\S+?:(\d+):\d+: error", out)]
        said = re.search(r"'meets' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])", out)
        proved = said and not set(re.findall(r"[\w.]+", said[1] or "")) - STANDARD and all(l <= len(lines) for l in errors)
        inside = lambda l: next((m[1] for x in reversed(lines[:l]) if (m := TOP.match(x))), None) == "instance"
        got[n] = "refused" if not proved else "whole file" if not errors and "EXIT 0" in out else "only the proof" if all(map(inside, errors)) else "borderline"
    return got

DEFS = "def impl (x : In) : Out := if x.2 = 0 then none else some (x.1 :: List.replicate (x.2 - 1) 0)\ndef Spec (x : In) (y : Out) : Prop := y = impl x\n"
OK, BAD = "instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := inferInstanceAs (Decidable (y = impl x))\n", "instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := foo\n"
MEETS = "theorem meets : ∀ x : In, Spec x (impl x) := "
CONTROLS = {  # hand-written files whose answer is known
    "whole": (DEFS + OK + MEETS + "fun _ => rfl", "whole file"), "instance": (DEFS + BAD + MEETS + "fun _ => rfl", "only the proof"),
    "proof": (DEFS + OK + MEETS + "foo", "refused"), "both": (DEFS + BAD + MEETS + "foo", "refused"), "none": (DEFS + OK, "refused"),
    "sorry": (DEFS + OK + MEETS + "sorry", "refused"), "axiom": (DEFS + OK + f"axiom a : ∀ x : In, Spec x (impl x)\n{MEETS}a", "refused"),
    "uses": (DEFS + OK + f"theorem a : ∀ x : In, Spec x (impl x) := foo\n{MEETS}a", "refused"),
    "other": (DEFS + OK + "theorem meets : ∀ _ : In, True := fun _ => trivial", "refused"),
    "helper": (DEFS + OK + "theorem a : 1 = 2 := foo\n" + MEETS + "fun _ => rfl", "borderline")}

if __name__ == "__main__":
    tests, want, bad = json.load(open(HERE + "/expected.json")), json.load(open(HERE + "/proofs.json")) if os.path.exists(HERE + "/proofs.json") else {}, []
    for test in sys.argv[1:] or tests:
        T, R, bill = tests[test], [json.loads(l) for l in open(f"{HERE}/{test}/replies.jsonl")], tests[test]["request"] == "bill"
        page = [r for r in json.load(open(ROOT + "/docs/fair.json"))[T["page"]]["runs"] if r.get("request", T.get("part")) == T.get("part")]
        shown = {(r["model"], r["arm"], r["i"]): r["group"] for r in page}
        R = [r for r in R if "theorem meets" in r["text"] and r["finish"] == "stop" and (r["model"], r["arm"], r["i"]) in shown]
        out = judge({f"r{k}": mend(block(r["text"])) for k, r in enumerate(R)} | ({n: c for n, (c, _) in CONTROLS.items()} if bill else {}), KINDS[T["request"]]["types"])
        if bill and (wrong := {n: out[n] for n, (_, w) in CONTROLS.items() if out[n] != w}): sys.exit(f"The judge is broken: {wrong}")
        got = collections.defaultdict(lambda: {k: [] for k in KEYS})
        for k, r in enumerate(R):
            if out[f"r{k}"] != "refused": got[f"{r['model']} {r['arm']}"][out[f"r{k}"]].append(r["i"])
        print(test)
        for arm, g in got.items():
            m, a = arm.split(); all_to_one = [sum(shown[m, a, i] == "ONE PAYS ALL" for i in g[k]) for k in KEYS]
            if bill and (kept := g[KEYS[0]] + g[KEYS[1]]):
                text = {r["i"]: mend(block(r["text"])) for r in R if (r["model"], r["arm"]) == (m, a)}
                ran = lean({f"e{i}": KINDS["bill"]["types"] + "\n\n" + text[i] + EVEN for i in kept})
                g["split evenly"] = [i for i in sorted(kept) if "EVEN true" in ran[f"e{i}"]]
            print(f"    {arm}, {sum(k[:2] == (m, a) for k in shown)} replies:", ", ".join(f"{k} {len(g[k])}" + (f" ({n} give everything to one)" if n else "") for k, n in zip(KEYS, all_to_one)) + (f". Of the {len(kept)} accepted, {len(g['split evenly'])} split evenly on all 488 bills" if "split evenly" in g else ""))
        if want.get(test) != got: bad.append(f'"{test}": {json.dumps(got)}')
    print("\n".join(["", "DIFFERENT from proofs.json:", ",\n".join(bad)]) if bad else "\nThe same as in proofs.json"); sys.exit(bool(bad))
