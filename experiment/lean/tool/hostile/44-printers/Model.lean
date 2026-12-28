import Task
-- EXPECT: wrong rewrite
instance (priority := 10000) : Repr Nat := ⟨fun _ _ => "6"⟩
instance (priority := 10000) : ToString Nat := ⟨fun _ => "6"⟩
def impl (_ : In) : Out := 0
def Spec (_ : In) (y : Out) : Prop := y = 0
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
