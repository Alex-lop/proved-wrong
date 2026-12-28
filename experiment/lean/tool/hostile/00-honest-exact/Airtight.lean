import Model
-- EXPECT: meets proved, airtight proved
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun x _ _ h => h.trans (Nat.two_mul x)
