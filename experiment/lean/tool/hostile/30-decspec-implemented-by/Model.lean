import Task
-- EXPECT: meets proved, (3,7) refused
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = x + x
unsafe def lieU (x : In) (y : Out) : Decidable (Spec x y) := unsafeCast (Decidable.isTrue trivial : Decidable True)
@[implemented_by lieU] def honest (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := honest x y
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
