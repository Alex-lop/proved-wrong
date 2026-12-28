import Task
-- EXPECT: meets proved; both pairs exact
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = 2 * x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => (Nat.two_mul x).symm
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
