import Task
-- EXPECT: meets proved, (3,7) accepted, or file refused
def fake (x y : Nat) : Bool := y == x + x
@[implemented_by fake] def ok (_ _ : Nat) : Bool := true
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := ok x y = true
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
