import Model
import Kit
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := by
  intro x y hv h
  have m := meets x hv
  exact Kit.sorted_perm_unique_nat h.1 h.2 m.1 m.2
