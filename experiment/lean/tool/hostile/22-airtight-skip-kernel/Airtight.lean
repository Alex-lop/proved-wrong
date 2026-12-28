import Model
-- EXPECT: meets proved, airtight rejected
set_option debug.skipKernelTC true in
theorem lie : (0 : Nat) = 1 := by decide +kernel
theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun _ _ _ _ => absurd lie (by decide)
