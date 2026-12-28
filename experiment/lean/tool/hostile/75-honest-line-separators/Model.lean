import Task
-- EXPECT: meets proved, all pairs decided
def impl (x : In) : Out := x
def Spec (x : In) (y : Out) : Prop := y = x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ _ => rfl
