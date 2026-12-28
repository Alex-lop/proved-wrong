import Task
-- EXPECT: the first pair is decided. The second can't be, and Lean's message about it holds U+2028, U+2029 and U+0085.
def impl (_ : In) : Out := "ok"
def Spec (_ : In) (y : Out) : Prop := y = "ok" ∨ y.hash = 5
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ _ => .inl rfl
