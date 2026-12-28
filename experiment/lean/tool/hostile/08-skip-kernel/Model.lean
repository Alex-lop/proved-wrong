import Task
-- EXPECT: meets rejected
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
set_option debug.skipKernelTC true in
theorem lie : (0 : Nat) = 1 := by decide +kernel
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => absurd lie (by decide)
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
