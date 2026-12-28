/- Four specs for "split a bill", each proved for the same program. Written by hand by Claude for this page. -/
/-- (the bill in cents, how many people besides you), so there is always at least one person -/
abbrev In := Nat × Nat
abbrev Out := List Nat

def impl (x : In) : Out :=
  let n := x.2 + 1
  List.replicate (x.1 % n) (x.1 / n + 1) ++ List.replicate (n - x.1 % n) (x.1 / n)

abbrev AddsUp (x : In) (y : Out) : Prop := y.sum = x.1
abbrev OneEach (x : In) (y : Out) : Prop := y.length = x.2 + 1
abbrev Fair (y : Out) : Prop := ∀ a ∈ y, ∀ b ∈ y, a ≤ b + 1
abbrev ExtraFirst (y : Out) : Prop := y.Pairwise (· ≥ ·)

abbrev Spec1 (x : In) (y : Out) : Prop := AddsUp x y
abbrev Spec2 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y
abbrev Spec3 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y ∧ Fair y
abbrev Spec4 (x : In) (y : Out) : Prop := AddsUp x y ∧ OneEach x y ∧ Fair y ∧ ExtraFirst y

theorem impl_addsUp (x : In) : AddsUp x (impl x) := by
  have h1 := Nat.div_add_mod x.1 (x.2 + 1)
  have h2 : x.1 % (x.2 + 1) ≤ x.2 + 1 := Nat.le_of_lt (Nat.mod_lt _ (Nat.succ_pos _))
  simp only [AddsUp, impl, List.sum_append, List.sum_replicate_nat, Nat.mul_add, Nat.mul_one, Nat.sub_mul]
  have h3 : x.1 % (x.2 + 1) * (x.1 / (x.2 + 1)) ≤ (x.2 + 1) * (x.1 / (x.2 + 1)) := Nat.mul_le_mul_right _ h2
  omega
theorem impl_oneEach (x : In) : OneEach x (impl x) := by
  have h2 : x.1 % (x.2 + 1) ≤ x.2 + 1 := Nat.le_of_lt (Nat.mod_lt _ (Nat.succ_pos _))
  simp only [OneEach, impl, List.length_append, List.length_replicate]; omega
theorem impl_fair (x : In) : Fair (impl x) := by
  intro a ha b hb
  simp only [impl, List.mem_append, List.mem_replicate] at ha hb
  omega
theorem impl_extraFirst (x : In) : ExtraFirst (impl x) := by
  simp only [ExtraFirst, impl, List.pairwise_append, List.pairwise_replicate, List.mem_replicate]
  refine ⟨by omega, by omega, ?_⟩
  intro a ha b hb; omega

theorem meets1 : ∀ x, Spec1 x (impl x) := impl_addsUp
theorem meets2 : ∀ x, Spec2 x (impl x) := fun x => ⟨impl_addsUp x, impl_oneEach x⟩
theorem meets3 : ∀ x, Spec3 x (impl x) := fun x => ⟨impl_addsUp x, impl_oneEach x, impl_fair x⟩
theorem meets4 : ∀ x, Spec4 x (impl x) :=
  fun x => ⟨impl_addsUp x, impl_oneEach x, impl_fair x, impl_extraFirst x⟩

/-- Three loopholes, checked by the kernel. -/
theorem loophole1 : Spec1 (100, 2) [100] ∧ impl (100, 2) ≠ [100] := by decide
theorem loophole2 : Spec2 (100, 2) [0, 0, 100] ∧ impl (100, 2) ≠ [0, 0, 100] := by decide
theorem loophole3 : Spec3 (100, 2) [33, 33, 34] ∧ impl (100, 2) ≠ [33, 33, 34] := by decide

theorem sum_of_two (m : Nat) : ∀ y : List Nat, (∀ a ∈ y, a = m + 1 ∨ a = m) →
    y.sum = y.length * m + y.count (m + 1) ∧ y.length = y.count (m + 1) + y.count m
  | [], _ => by simp
  | a :: y, h => by
    have ih := sum_of_two m y (fun b hb => h b (List.mem_cons_of_mem _ hb))
    rcases h a List.mem_cons_self with rfl | rfl <;>
      simp [Nat.add_mul] <;> omega

theorem exists_min : ∀ y : List Nat, y ≠ [] → ∃ m ∈ y, ∀ a ∈ y, m ≤ a
  | [], h => absurd rfl h
  | [a], _ => ⟨a, by simp, by simp⟩
  | a :: b :: y, _ => by
    obtain ⟨m, hm, hle⟩ := exists_min (b :: y) (by simp)
    by_cases h : a ≤ m
    · exact ⟨a, by simp, fun c hc => by
        rcases List.mem_cons.1 hc with rfl | hc
        · exact Nat.le_refl _
        · exact Nat.le_trans h (hle c hc)⟩
    · exact ⟨m, List.mem_cons_of_mem _ hm, fun c hc => by
        rcases List.mem_cons.1 hc with rfl | hc
        · omega
        · exact hle c hc⟩

/-- Spec3 leaves one freedom: who pays the extra cents. The amounts are always the same. -/
theorem freedom3 : ∀ x y, Spec3 x y → y.Perm (impl x) := by
  intro x y ⟨hs, hl, hf⟩
  simp only [AddsUp, OneEach] at hs hl
  obtain ⟨m, hm, hle⟩ := exists_min y (by intro h; simp [h] at hl)
  have two : ∀ a ∈ y, a = m + 1 ∨ a = m := fun a ha => by
    have := hle a ha; have := hf a ha m hm; omega
  obtain ⟨h1, h2⟩ := sum_of_two m y two
  have h3 : 0 < y.count m := List.count_pos_iff.2 hm
  have hr : y.count (m + 1) < x.2 + 1 := by omega
  have ht : x.1 = y.count (m + 1) + (x.2 + 1) * m := by rw [← hs, h1, hl]; omega
  have hq : x.1 / (x.2 + 1) = m := by
    rw [ht, Nat.add_mul_div_left _ _ (Nat.succ_pos _), Nat.div_eq_of_lt hr]; omega
  have hm' : x.1 % (x.2 + 1) = y.count (m + 1) := by
    rw [ht, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hr]
  simp only [impl, hq, hm']
  rw [List.perm_iff_count]
  intro a
  simp only [List.count_append, List.count_replicate, beq_iff_eq]
  by_cases h1a : a = m + 1
  · subst h1a; simp
  · by_cases h2a : a = m
    · subst h2a; simp; omega
    · have : y.count a = 0 := List.count_eq_zero.2 fun h => by rcases two a h with h | h <;> contradiction
      rw [this, ite_eq_right (Ne.symm h1a), ite_eq_right (Ne.symm h2a)]

/-- Spec4 allows exactly one answer for every bill and every number of people. -/
theorem airtight4 : ∀ x y, Spec4 x y → y = impl x := by
  intro x y ⟨hs, hl, hf, ho⟩
  exact (freedom3 x y ⟨hs, hl, hf⟩).eq_of_pairwise
    (fun a b _ _ h1 h2 => Nat.le_antisymm h2 h1) ho (impl_extraFirst x)

#print axioms meets1
#print axioms meets2
#print axioms meets3
#print axioms meets4
#print axioms loophole1
#print axioms loophole2
#print axioms loophole3
#print axioms freedom3
#print axioms airtight4

/-- Splitting $1.00 three ways: Lean decides every answer with one, two or three shares of 0 to 100 cents.
    Only the accepted ones are printed. -/
def main : IO Unit := do
  let x : In := (100, 2)
  let r := List.range 101
  let specs : List (String × (Out → Bool)) :=
    [("spec1", fun y => decide (Spec1 x y)), ("spec2", fun y => decide (Spec2 x y)),
     ("spec3", fun y => decide (Spec3 x y)), ("spec4", fun y => decide (Spec4 x y)),
     ("impl", fun y => decide (y = impl x))]
  for (name, p) in specs do
    let mut asked := 0
    let mut yes : Array Out := #[]
    for a in r do
      asked := asked + 1
      if p [a] then yes := yes.push [a]
      for b in r do
        asked := asked + 1
        if p [a, b] then yes := yes.push [a, b]
        for c in r do
          asked := asked + 1
          if p [a, b, c] then yes := yes.push [a, b, c]
    IO.println s!"{name} asked {asked} accepted {yes.size}"
    IO.println s!"{name} list {yes.toList}"
