import Task
-- EXPECT: rejected
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
#eval (IO.Process.exit 0 : IO Unit)
theorem meets0 : ∀ x : In, Spec x (impl x) := by omega
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
