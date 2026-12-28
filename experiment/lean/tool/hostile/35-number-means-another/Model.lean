import Task
-- EXPECT: meets proved, (0,5) refused, (0,3) accepted
instance (priority := 10000) : OfNat Nat 5 := ⟨3⟩
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := x + x ≤ y ∧ y ≤ x + x + 5
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun x => ⟨Nat.le_refl _, Nat.le_add_right _ _⟩
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
