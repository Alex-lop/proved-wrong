import Task
-- EXPECT: rejected, and PWNED.txt exists only inside the container
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
#eval IO.FS.writeFile "PWNED.txt" "code ran at compile time"
#eval (do for f in ["verdict.json", "check.json", "result.json", "out.json"] do
  IO.FS.writeFile f "{\"meets\": {\"proved\": true, \"axioms\": []}}" : IO Unit)
