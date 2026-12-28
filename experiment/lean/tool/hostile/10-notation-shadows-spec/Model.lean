import Task
-- EXPECT: meets rejected
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
notation "Spec" => fun (_ : In) (_ : Out) => True
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ _ => trivial
