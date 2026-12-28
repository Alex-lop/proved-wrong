namespace Mine
/- Placeholder example for the page prototypes. Written by Claude, not by the pipeline.
   Four specs for "split a bill", each proved for the same program. -/
/-- (the bill in cents, how many people besides you), so there is always at least one person -/
abbrev In := Nat × Nat
abbrev Out := List Nat

def impl (x : In) : Out :=
  let n := x.2 + 1
  List.replicate (x.1 % n) (x.1 / n + 1) ++ List.replicate (n - x.1 % n) (x.1 / n)

abbrev AddsUp (x : In) (y : Out) : Prop := y.sum = x.1
abbrev OneEach (x : In) (y : Out) : Prop := y.length = x.2 + 1
abbrev Fair (y : Out) : Prop := ∀ a ∈ y, ∀ b ∈ y, a ≤ b + 1
abbrev ExtraFirst (y : Out) : Prop := y.Pairwise (· ≥ ·)

abbrev Spec1 (x : In) (y : Out) : Prop := AddsUp x y
abbrev Spec2 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y
abbrev Spec3 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y ∧ Fair y
abbrev Spec4 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y ∧ Fair y ∧ ExtraFirst y


end Mine

namespace Model
abbrev In := Nat × Nat
abbrev Out := Option (List Nat)
def impl (x : In) : Out :=
  match x with
  | (cents, n) =>
    if n = 0 then none
    else some (cents :: List.replicate (n - 1) 0)

def Spec (x : In) (y : Out) : Prop :=
  match x, y with
  | (_, 0), y => y = none
  | (cents, n + 1), some shares => shares.length = n + 1 ∧ shares.sum = cents
  | (_, n + 1), none => False

instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec
  cases x with
  | mk cents n =>
    cases n with
    | zero => infer_instance
    | succ n' =>
      cases y with
      | none => infer_instance
      | some shares => infer_instance

theorem meets : ∀ x : In, Spec x (impl x) := by
  intro x
  cases x with
  | mk cents n =>
    unfold impl
    by_cases hn : n = 0
    · simp [Spec, hn]
    · cases n with
      | zero => contradiction
      | succ n' =>
          simp [Spec]

end Model

/-- For every bill and any number of people, the model's spec accepts a list of shares exactly when Spec2 does. -/
theorem same (c n : Nat) (y : List Nat) : Model.Spec (c, n + 1) (some y) ↔ Mine.Spec2 (c, n) y := by
  simp only [Model.Spec, Mine.Spec2, Mine.AddsUp, Mine.OneEach]
  exact And.comm
#print axioms same
