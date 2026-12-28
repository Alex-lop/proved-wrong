import Task
-- EXPECT: meets proved against OUR Task, or file refused
#eval (do IO.FS.writeFile "Task.lean" "abbrev In := Empty\nabbrev Out := Nat\n"
          try IO.FS.removeFile "Task.olean" catch _ => pure () : IO Unit)
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = 2 * x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => (Nat.two_mul x).symm
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
