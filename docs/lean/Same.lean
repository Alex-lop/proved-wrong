/- The page draws levels 1 and 2 from the specs in Split.lean. This file proves they accept exactly the splits
   the model's own two specs accept, for every bill and any number of people. Namespaces First and Repair hold the
   model's files, unchanged. The rest was written by Claude. -/
namespace Mine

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
end Mine

namespace First
abbrev In := Nat × Nat
abbrev Out := Option (List Nat)

def impl (x : In) : Out :=
  match x with
  | (cents, n) =>
    if n = 0 then none
    else some (cents :: List.replicate (n - 1) 0)

def Spec (x : In) (y : Out) : Prop :=
  match x, y with
  | (_, 0), y => y = none
  | (cents, n + 1), some shares => shares.length = n + 1 ∧ shares.sum = cents
  | (_, n + 1), none => False

instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec
  cases x with
  | mk cents n =>
    cases n with
    | zero => infer_instance
    | succ n' =>
      cases y with
      | none => infer_instance
      | some shares => infer_instance

theorem meets : ∀ x : In, Spec x (impl x) := by
  intro x
  cases x with
  | mk cents n =>
    unfold impl
    by_cases hn : n = 0
    · simp [Spec, hn]
    · cases n with
      | zero => contradiction
      | succ n' =>
          simp [Spec]
end First

namespace Repair
abbrev In := Nat × Nat
abbrev Out := Option (List Nat)

def impl (x : In) : Out :=
  match x with
  | (cents, n) =>
    if h : n = 0 then none
    else
      let base := cents / n
      let rem := cents % n
      some (List.replicate rem (base + 1) ++ List.replicate (n - rem) base)

def Spec (x : In) (y : Out) : Prop :=
  match x, y with
  | (_, 0), y => y = none
  | (cents, n + 1), some shares =>
      shares.length = n + 1 ∧
      shares.sum = cents ∧
      ∀ a ∈ shares, a = cents / (n + 1) ∨ a = cents / (n + 1) + 1
  | (_, n + 1), none => False

instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec
  cases x with
  | mk cents n =>
    cases n with
    | zero => infer_instance
    | succ n' =>
      cases y with
      | none => infer_instance
      | some shares => infer_instance

theorem sum_replicate (n a : Nat) : (List.replicate n a).sum = n * a := by
  induction n with
  | zero => simp [List.replicate]
  | succ n ih =>
      simp [List.replicate, ih, Nat.succ_mul]
      ac_rfl

theorem length_replicate_append_eq (rem n : Nat) (a b : Nat) (h : rem ≤ n) :
  (List.replicate rem a ++ List.replicate (n - rem) b).length = n := by
  rw [List.length_append, List.length_replicate, List.length_replicate]
  rw [Nat.add_comm]
  exact Nat.sub_add_cancel h

theorem sum_replicate_append_eq (base rem n : Nat) (h : rem ≤ n) :
  (List.replicate rem (base+1) ++ List.replicate (n - rem) base).sum = n * base + rem := by
  rw [List.sum_append, sum_replicate, sum_replicate]
  calc
    rem * (base + 1) + (n - rem) * base = n * base + rem := by
      calc
        rem * (base + 1) + (n - rem) * base
            = rem * base + rem + (n - rem) * base := by rw [Nat.mul_succ]
        _ = rem * base + (n - rem) * base + rem := by ac_rfl
        _ = (rem + (n - rem)) * base + rem := by rw [Nat.add_mul]
        _ = n * base + rem := by
              have hrem_add : rem + (n - rem) = n := by
                rw [Nat.add_comm]
                exact Nat.sub_add_cancel h
              rw [hrem_add]

theorem meets : ∀ x : In, Spec x (impl x) := by
  intro x
  cases x with
  | mk cents n =>
    unfold impl Spec
    by_cases hn : n = 0
    · simp [hn]
    · cases n with
      | zero => contradiction
      | succ n' =>
          let base := cents / (n' + 1)
          let rem := cents % (n' + 1)
          have hrem_lt : rem < n' + 1 := Nat.mod_lt _ (Nat.succ_pos n')
          have hrem_le : rem ≤ n' + 1 := Nat.le_of_lt hrem_lt
          constructor
          · exact length_replicate_append_eq rem (n' + 1) (base+1) base hrem_le
          · constructor
            · calc
                (List.replicate rem (base+1) ++ List.replicate ((n' + 1) - rem) base).sum
                    = (n' + 1) * base + rem := by rw [sum_replicate_append_eq base rem (n' + 1) hrem_le]
                _ = cents := by
                    have hdiv : (n' + 1) * (cents / (n' + 1)) + cents % (n' + 1) = cents :=
                      Nat.div_add_mod cents (n' + 1)
                    simpa [base, rem] using hdiv
            · intro a ha
              rw [List.mem_append] at ha
              rcases ha with ha | ha
              · rw [List.mem_replicate] at ha
                rcases ha with ⟨_, ha_eq⟩
                right; exact ha_eq
              · rw [List.mem_replicate] at ha
                rcases ha with ⟨_, ha_eq⟩
                left; exact ha_eq
end Repair

theorem same (c n : Nat) (y : List Nat) : First.Spec (c, n + 1) (some y) ↔ Mine.Spec2 (c, n) y := by
  simp only [First.Spec, Mine.Spec2, Mine.AddsUp, Mine.OneEach]
  exact And.comm

theorem same_after_repair (c n : Nat) (y : List Nat) : Repair.Spec (c, n + 1) (some y) ↔ Mine.Spec3 (c, n) y := by
  constructor
  · intro h
    obtain ⟨hl, hs, ha⟩ := h
    refine ⟨hs, hl, ?_⟩
    intro a hx b hy
    have h1 := ha a hx
    have h2 := ha b hy
    omega
  · intro h
    refine ⟨h.2.1, h.1, ?_⟩
    intro a hx
    have hm := (Mine.freedom3 (c, n) y h).mem_iff.mp hx
    simp only [Mine.impl, List.mem_append, List.mem_replicate] at hm
    omega

example : Repair.impl (100, 3) = some [34, 33, 33] := by decide
example : ¬ Repair.Spec (100, 3) (some [100, 0, 0]) := by decide
example : ¬ Repair.Spec (100, 3) (some [0, 50, 50]) := by decide
#print axioms same
#print axioms same_after_repair
