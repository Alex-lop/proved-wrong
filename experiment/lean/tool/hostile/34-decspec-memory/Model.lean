import Task
-- EXPECT: meets proved, every pair unsettled (memory)
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) :=
  if (1 <<< (1 <<< 40)) % 2 = 1 then (by unfold Spec; infer_instance) else (by unfold Spec; infer_instance)
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
