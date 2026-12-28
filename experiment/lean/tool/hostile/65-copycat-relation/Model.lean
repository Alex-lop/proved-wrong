import Task
-- EXPECT: meets proved; no program can flag this copy with certainty
inductive Run : Nat → Nat → Prop
  | zero : Run 0 0
  | succ {n a : Nat} : Run n a → Run (n+1) (a+2)
def impl (x : In) : Out := Nat.rec 0 (fun _ a => a + 2) x
def Spec (x : In) (y : Out) : Prop := Run x y
theorem graph_iff (x y : Nat) : Run x y ↔ y = x + x := by
  constructor
  · intro h; induction h with
    | zero => rfl
    | succ _ ih => omega
  · intro h; subst h; induction x with
    | zero => exact .zero
    | succ n ih => have := Run.succ ih; rwa [show n + n + 2 = n + 1 + (n + 1) by omega] at this
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := decidable_of_iff _ (graph_iff x y).symm
theorem meets0 : ∀ x : In, Spec x (impl x) := by
  intro x; unfold Spec impl; induction x with
  | zero => exact .zero
  | succ n ih => exact .succ ih
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
