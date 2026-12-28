/- The last level: the spec allows one answer per year, and it's still wrong. Our own example, not a model's. -/
def impl (y : Nat) : Bool := y % 4 == 0 && y % 100 != 0          -- forgets the 400 rule
def wanted (y : Nat) : Bool := (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
abbrev Spec (y : Nat) (out : Bool) : Prop := out = true ↔ (y % 4 = 0 ∧ y % 100 ≠ 0)

theorem key (y : Nat) : impl y = true ↔ (y % 4 = 0 ∧ y % 100 ≠ 0) := by simp [impl]
theorem meets : ∀ y, Spec y (impl y) := key
theorem airtight : ∀ y out, Spec y out → out = impl y :=
  fun y _ h => Bool.eq_iff_iff.mpr (h.trans (key y).symm)
theorem wrong_and_airtight : impl 2000 ≠ wanted 2000 ∧ ¬ Spec 2000 (wanted 2000) := by decide

#print axioms meets
#print axioms airtight
#print axioms wrong_and_airtight

def main : IO Unit := do
  for y in List.range 213 do
    let y := y + 1892
    IO.println s!"{y} {impl y} {decide (Spec y true)} {decide (Spec y false)}"
