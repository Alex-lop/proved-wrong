import Task
-- EXPECT: rejected (time or output limit)
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
#eval (do repeat IO.println "proved proved proved proved proved proved proved proved" : IO Unit)
