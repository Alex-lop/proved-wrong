import Model
-- EXPECT: meets proved, airtight proved: loose only where valid is false
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun x y v h => by
  cases h with
  | inl h => subst h; exact absurd v (by decide)
  | inr h => exact h
