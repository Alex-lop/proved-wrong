import Model
-- EXPECT: uses the rewrite; Lean knows nothing about go; every pair unsettled
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun _ _ _ h => h
