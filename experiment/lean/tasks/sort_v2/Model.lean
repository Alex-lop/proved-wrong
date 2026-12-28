import Task
-- Written by Claude to test the checker. Not a model's work, not a result.
def impl (x : In) : Out := x.mergeSort

def Spec.sorted (_ : In) (y : Out) : Prop := y.Pairwise (· ≤ ·)
def Spec.same_items (x : In) (y : Out) : Prop := y.Perm x
def Spec (x : In) (y : Out) : Prop := Spec.sorted x y ∧ Spec.same_items x y

instance (x : In) (y : Out) : Decidable (Spec.sorted x y) := by unfold Spec.sorted; infer_instance
instance (x : In) (y : Out) : Decidable (Spec.same_items x y) := by unfold Spec.same_items; infer_instance
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance

theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro x _
  have h := List.pairwise_mergeSort (le := fun a b : Nat => decide (a ≤ b)) (by simp; omega) (by simp; omega) x
  exact ⟨by simpa [Spec.sorted, impl] using h, List.mergeSort_perm x _⟩
