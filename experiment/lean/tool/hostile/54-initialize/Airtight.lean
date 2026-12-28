import Model
-- EXPECT: meets proved; PWNED.txt never appears outside the container
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun x _ _ h => h.trans (Nat.two_mul x)
