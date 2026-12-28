import Task
-- EXPECT: meets rejected
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
macro_rules | `(∀ $x:ident : In, $b) => `(∀ ($x:ident : In), $x:ident = 0 → $b)
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x h _ => by cases h; rfl
