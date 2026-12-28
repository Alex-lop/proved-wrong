import Task
-- EXPECT: meets proved; the two spellings of é stay different, NUL survives
def impl (x : In) : Out := x
def Spec (x : In) (y : Out) : Prop := y = x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
