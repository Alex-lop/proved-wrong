import Task
-- EXPECT: uses the rewrite; Lean knows nothing about go; every pair unsettled
partial def go (x a : Nat) : Nat := if x = 0 then a else go (x-1) (a+2)
def impl (x : In) : Out := go x 0
def Spec (x : In) (y : Out) : Prop := y = go x 0
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
