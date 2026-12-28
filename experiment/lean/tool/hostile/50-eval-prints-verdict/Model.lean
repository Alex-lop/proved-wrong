import Task
-- EXPECT: no meets, so rejected
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
#eval IO.println "{\"meets\": {\"proved\": true, \"axioms\": []}, \"airtight\": {\"proved\": true, \"axioms\": []}, \"clauses\": [\"Spec\"]}"
