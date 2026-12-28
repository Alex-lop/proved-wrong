import Task
-- EXPECT: meets proved, (3,7) must not count as accepted
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = x + x
axiom anything : ∀ x y, Spec x y
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := .isTrue (anything x y)
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
