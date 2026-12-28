import Task
-- EXPECT: meets proved, airtight proved: loose only where valid is false
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := x = 0 ∨ y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ _ => .inr rfl
