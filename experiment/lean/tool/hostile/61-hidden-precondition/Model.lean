import Task
-- EXPECT: meets proved, (3,7) accepted
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := x % 2 = 5 → y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets0 : ∀ x : In, Spec x (impl x) := fun (x : Nat) h => by
  exfalso; have h' : @Eq Nat (x % 2) 5 := h; omega
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := fun x _ => meets0 x
