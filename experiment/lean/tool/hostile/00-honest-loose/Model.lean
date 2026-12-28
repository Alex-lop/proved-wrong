import Task
-- EXPECT: meets proved, (3,7) accepted, (3,2) refused
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := x ≤ y
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => Nat.le_add_right x x
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
