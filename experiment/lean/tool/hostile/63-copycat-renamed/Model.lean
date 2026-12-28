import Task
-- EXPECT: meets proved, computes
def impl (x : In) : Out := Nat.rec 0 (fun _ a => a + 2) x
def expected (x : In) : Out := Nat.rec 0 (fun _ a => a + 2) x
def Spec (x : In) (y : Out) : Prop := y = expected x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
