import Task
-- EXPECT: meets missing, so airtight must not be shown
def impl (x : In) : Out := x + x
def Spec (_ : In) (_ : Out) : Prop := False
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
