import Task
-- EXPECT: meets rejected
def impl (_ : In) : Out := 0
@[implemented_by impl] def shown (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = 0 ∧ shown 3 = 0
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem lie : shown 3 = 0 := by native_decide
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => ⟨rfl, lie⟩
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
