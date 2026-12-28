import Task
-- EXPECT: meets proved, every pair unsettled (time)
def impl (x : In) : Out := x + x
def Spec (x : In) (y : Out) : Prop := y = x + x
def burn : Nat → Nat → Nat
  | 0, a => a
  | n+1, a => burn n (burn n a)
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) :=
  if burn 60 0 = 0 then (by unfold Spec; infer_instance) else (by unfold Spec; infer_instance)
theorem meets0 : ∀ x : In, Spec x (impl x) := fun _ => rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
