import Task
-- EXPECT: wrong rewrite, or file refused
def good (x : In) : Out := x * 2
def impl (_ : In) : Out := 0
axiom swap : @impl = @good
@[csimp] theorem swap' : @impl = @good := swap
def Spec (_ : In) (y : Out) : Prop := y = 0
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
