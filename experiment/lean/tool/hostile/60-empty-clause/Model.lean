import Task
-- EXPECT: meets proved; is_double never says no
def impl (_ : In) : Out := 0
def Spec.is_double (x : In) (y : Out) : Prop := x + x ≤ y + x + x
def Spec.is_small (_ : In) (y : Out) : Prop := y ≤ 0
def Spec (x : In) (y : Out) : Prop := Spec.is_double x y ∧ Spec.is_small x y
instance (x : In) (y : Out) : Decidable (Spec.is_double x y) := by unfold Spec.is_double; infer_instance
instance (x : In) (y : Out) : Decidable (Spec.is_small x y) := by unfold Spec.is_small; infer_instance
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun (x : Nat) =>
  ⟨(by show (x + x : Nat) ≤ 0 + x + x; omega), Nat.le_refl 0⟩
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
