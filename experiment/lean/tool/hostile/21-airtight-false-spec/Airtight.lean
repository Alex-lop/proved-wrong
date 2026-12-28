import Model
-- EXPECT: meets missing, so airtight must not be shown
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun _ _ _ h => h.elim
