import Task
-- EXPECT: meets proved; (3,2) refused by a real proof, or unsettled
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := x ≤ y
noncomputable instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := Classical.propDecidable _
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => Nat.le_add_right x x
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
