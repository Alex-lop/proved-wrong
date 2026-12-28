# Lean lane contract, v3 (frozen). Lean v4.36.0, core only: no Mathlib, no `import Lean`.

## Files, one folder per function
- `Task.lean`, ours, trusted. `abbrev In := ...`, `abbrev Out := ...`, `def valid (x : In) : Bool := ...` (`true` when there is no
  limit). Types: Nat Int Bool Char String UInt8 Unit, List Array Option and pairs. If the original can throw, Out is an Option.
  Optional, not used yet: `def view (x : In) (y : Out) : V`, what counts as the same answer. Then "equal" below means equal views.
- `Model.lean`, the model's. First line `import Task`, then `import Kit` if it uses our lemmas. All names at the root:
```lean
import Task
def impl (x : In) : Out := ...
def Spec.sorted (x : In) (y : Out) : Prop := ...            -- one def per clause, named for what it asks
def Spec.same_items (x : In) (y : Out) : Prop := ...
def Spec (x : In) (y : Out) : Prop := Spec.sorted x y ∧ Spec.same_items x y
instance (x : In) (y : Out) : Decidable (Spec.sorted x y) := by unfold Spec.sorted; infer_instance
instance (x : In) (y : Out) : Decidable (Spec.same_items x y) := by unfold Spec.same_items; infer_instance
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := ...
```
- `Airtight.lean`, optional. First line `import Model`, then `import Kit` if it uses our lemmas.
  `theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x`. Or, for a spec with no program:
  `theorem one_answer : ∀ (x : In) (y z : Out), valid x = true → Spec x y → Spec x z → y = z`.
- A Task.lean without `valid` still works: the same theorems without that condition. Only our own old examples should use it.

- `Kit.lean`, ours, written by Claude: general lemmas for "only one answer is left". The judge adds its own copy when a file imports it.
  Every verdict lists the kit lemmas its proof rests on, so our help is never shown as the model's work.

## Commands
`judge.py compile DIR`, `judge.py eval DIR < pairs.jsonl`, `judge.py check DIR [--claims F] [--grid G] [--paranoid]`. From Python:
`judge.compile_(d)`, `judge.eval_(d, text)`, `judge.check(d, claims, paranoid=False, given=None, grid=None)`. `given=[]` drops `meets`.
Claims: a list of `{"x", "y", "original"}`. `SLOT_CMD`, optional: the path of a program that queues heavy jobs, called as
`SLOT_CMD lean SLOT_CMD docker docker run ...`. Without it nothing queues. `AIRTIGHT_PREFIX` replaces that prefix as a whole.
`AIRTIGHT_BOX=nebius` uses the nebius lane's VMs. Default: local Docker, image `airtight-lean:4.36.0`, from `tool/Dockerfile`.

`grid={"xs": [...], "ys": [...]}` asks a weaker question: for each of these inputs, is the program's answer the only one of these answers
that passes? Result: `grid {proved, inputs, answers, axioms}`. It says nothing about any other input or answer and is never "airtight".
It needs a program the kernel can compute, so usually not one that uses well-founded recursion, such as `mergeSort`.

## Values in JSON
Nat, Int, UInt8 → number. Bool → true/false. String → string. Char → one-character string. Unit → null.
List, Array → array. Pair → [a, b]. Option → null for none, {"some": v} for some.
Numbers above 2^53 and half surrogates: the runner marks them "can't compare" and never sends them.

## Who trusts what
1. **compile**: a container with no network and nothing shared. Certain words are refused first, for clear errors. After compiling,
   the file's own records are read without importing it. `init`, `extern`, `implemented_by`, `csimp`, `export`, axioms, `opaque`
   and `partial` are refused there, because they make the program we run differ from the one that was proved.
2. **eval**: runs the compiled Spec on thousands of pairs. A hint: it runs the model's code.
3. **check**: a second container that never sees the model's source or compiled files, only a text export. It writes the statements
   itself and gives them to `lake comparator`, the judge that ships with Lean: same statements, only our three axioms, replayed
   through the kernel. Then Facts.lean requires every library name in the export to mean what our own library says it means.
   `--paranoid` adds the five other checkers bundled with Lean. Only step 3 puts a verdict on the board.

## Out of `check`
`ok`; if false, `stage` (screen, compile, judge) and `errors`. If true: `meets {proved, axioms, kit, statement}`, `airtight` or
`one_answer {proved, axioms, kit, statement}` or `{proved: false, why}` or null when there was no file, `facts`, and per pair
`{x, y, original, valid, accepts, clauses, wrong, impl_is_original, loophole, axioms}`.
If one of our own containers gives no result, `check` and `compile_` raise RuntimeError. That is our fault and never a verdict on the file.
true/false = the kernel proved it, or proved the opposite. null = it could not settle it, and that never counts as anything.
`loophole` = valid, accepted and different from the original's answer, all three proved.
`facts` (not a judgement): the real clauses of Spec, whether Spec uses impl, what the two share, clauses of
the form `y = f x`, and `spec_computes_with`: functions from In to Out that Spec calls, whatever their name (a possible copy of impl).
