import Model
import Kit
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := by
  intro x y hv h
  have m := meets x hv
  refine Kit.option_unique (h.2.2.trans m.2.2.symm) fun a b ha hb => ?_
  have := Kit.cut_first_unique ((h.1 a ha).symm.trans (m.1 b hb)) (h.2.1 a ha) (m.2.1 b hb)
  exact Prod.ext this.1 this.2
