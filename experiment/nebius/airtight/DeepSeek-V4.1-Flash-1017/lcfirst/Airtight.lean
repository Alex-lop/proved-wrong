import Model
/-! Kit: ways to prove that a Spec allows only ONE answer. Core Lean 4.36.0, no imports.
Every lemma is stated for "two answers y and z that both pass", or directly as "y = the answer". -/
namespace Kit
universe u v
variable {α : Type u} {β : Type v}

/-! ## 0. From "any two answers are equal" to `airtight` -/

/-- `apply Kit.by_meets (meets x hv) h` leaves: `∀ y z, Spec x y → Spec x z → y = z`. -/
theorem by_meets {P : β → Prop} {a y : β} (ha : P a) (hy : P y)
    (uniq : ∀ y z, P y → P z → y = z) : y = a := uniq _ _ hy ha

/-- Undoing the answer gives the input, and `impl` redoes every canonical answer. -/
theorem of_roundtrip {f : α → β} {g : β → α} {C : β → Prop}
    (rt : ∀ y, C y → f (g y) = y) {x : α} {y : β} (hx : g y = x) (hc : C y) : y = f x := by
  subst hx; exact (rt y hc).symm

/-! ## 1. Lists: same length and same element at every index -/

theorem ext_get? {y z : List α} (hl : y.length = z.length)
    (h : ∀ i, i < y.length → y[i]? = z[i]?) : y = z := by
  apply List.ext_getElem? ; intro i
  by_cases hi : i < y.length
  · exact h i hi
  · rw [List.getElem?_eq_none (by omega), List.getElem?_eq_none (by omega)]

theorem ext_get! [Inhabited α] {y z : List α} (hl : y.length = z.length)
    (h : ∀ i, i < y.length → y[i]! = z[i]!) : y = z := by
  apply List.ext_getElem hl ; intro i h1 h2
  have := h i h1
  simpa [h1, h2] using this

/-- Two lists are equal when a one-to-one function sends them to the same list. -/
theorem eq_of_map_eq {f : α → β} {y z : List α}
    (inj : ∀ a b, a ∈ y → b ∈ z → f a = f b → a = b) (h : y.map f = z.map f) : y = z := by
  induction y generalizing z with
  | nil => cases z <;> simp_all
  | cons a y ih =>
    cases z with
    | nil => simp at h
    | cons b z =>
      simp only [List.map_cons, List.cons.injEq] at h
      rw [inj a b (by simp) (by simp) h.1, ih (fun a b ha hb => inj a b (by simp [ha]) (by simp [hb])) h.2]

/-! ## 2. Sorted lists -/

/-- Sorted (repeats allowed) and a permutation of the same input. -/
theorem sorted_perm_unique {le : α → α → Prop} (anti : ∀ a b, le a b → le b a → a = b)
    {x y z : List α} (hy : y.Pairwise le) (py : y.Perm x) (hz : z.Pairwise le) (pz : z.Perm x) :
    y = z :=
  List.Perm.eq_of_pairwise (fun a b _ _ => anti a b) hy hz (py.trans pz.symm)

theorem sorted_perm_unique_nat {x y z : List Nat} (hy : y.Pairwise (· ≤ ·)) (py : y.Perm x)
    (hz : z.Pairwise (· ≤ ·)) (pz : z.Perm x) : y = z :=
  sorted_perm_unique (fun _ _ => Nat.le_antisymm) hy py hz pz

theorem sorted_perm_unique_int {x y z : List Int} (hy : y.Pairwise (· ≤ ·)) (py : y.Perm x)
    (hz : z.Pairwise (· ≤ ·)) (pz : z.Perm x) : y = z :=
  sorted_perm_unique (fun _ _ => Int.le_antisymm) hy py hz pz

/-- Strictly sorted (so no repeats) with the same members. -/
theorem strict_sorted_unique {lt : α → α → Prop} (asymm : ∀ a b, lt a b → lt b a → False)
    {y z : List α} (hy : y.Pairwise lt) (hz : z.Pairwise lt) (h : ∀ a, a ∈ y ↔ a ∈ z) : y = z := by
  induction y generalizing z with
  | nil => cases z with
    | nil => rfl
    | cons b z => exact absurd ((h b).2 (by simp)) (by simp)
  | cons a y ih =>
    cases z with
    | nil => exact absurd ((h a).1 (by simp)) (by simp)
    | cons b z =>
      rw [List.pairwise_cons] at hy hz
      have hab : a = b := by
        have h1 := (h a).1 (by simp)
        have h2 := (h b).2 (by simp)
        rcases List.mem_cons.1 h1 with e | m1
        · exact e
        · rcases List.mem_cons.1 h2 with e | m2
          · exact e.symm
          · exact (asymm _ _ (hy.1 b m2) (hz.1 a m1)).elim
      subst hab
      rw [ih hy.2 hz.2]
      intro c
      have hc := h c
      simp only [List.mem_cons] at hc
      constructor
      · intro m
        rcases hc.1 (Or.inr m) with e | m' 
        · subst e; exact (asymm _ _ (hy.1 c m) (hy.1 c m)).elim
        · exact m'
      · intro m
        rcases hc.2 (Or.inr m) with e | m'
        · subst e; exact (asymm _ _ (hz.1 c m) (hz.1 c m)).elim
        · exact m'

theorem strict_sorted_unique_nat {y z : List Nat} (hy : y.Pairwise (· < ·)) (hz : z.Pairwise (· < ·))
    (h : ∀ a, a ∈ y ↔ a ∈ z) : y = z :=
  strict_sorted_unique (fun a b h1 h2 => by omega) hy hz h

theorem strict_sorted_unique_int {y z : List Int} (hy : y.Pairwise (· < ·)) (hz : z.Pairwise (· < ·))
    (h : ∀ a, a ∈ y ↔ a ∈ z) : y = z :=
  strict_sorted_unique (fun a b h1 h2 => by omega) hy hz h

/-! ## 3. Keeping some elements, in order -/

/-- A sublist whose elements all pass `p`, and as long as the number that pass: it is the filter. -/
theorem filter_unique {p : α → Bool} {x y : List α} (hs : y.Sublist x)
    (hp : ∀ a, a ∈ y → p a = true) (hl : y.length = x.countP p) : y = x.filter p := by
  have h1 : y.Sublist (x.filter p) := by
    have := hs.filter p
    rwa [List.filter_eq_self.2 hp] at this
  exact h1.eq_of_length (by rw [hl, List.countP_eq_length_filter])

/-! ## 4. Cutting and joining -/

/-- Cut at the FIRST `c`: the part before has no `c`. -/
theorem cut_first_unique {c : α} {a b a' b' : List α} (h : a ++ c :: b = a' ++ c :: b')
    (ha : c ∉ a) (ha' : c ∉ a') : a = a' ∧ b = b' := by
  induction a generalizing a' with
  | nil => cases a' with
    | nil => simpa using h
    | cons d a' =>
      simp only [List.nil_append, List.cons_append, List.cons.injEq] at h
      exact (ha' (by simp [h.1])).elim
  | cons d a ih =>
    cases a' with
    | nil =>
      simp only [List.nil_append, List.cons_append, List.cons.injEq] at h
      exact (ha (by simp [h.1])).elim
    | cons d' a' =>
      simp only [List.cons_append, List.cons.injEq] at h
      simp only [List.mem_cons, not_or] at ha ha'
      have := ih h.2 ha.2 ha'.2
      simp [h.1, this]

/-- Cut at the first place a whole separator `sep` starts. -/
theorem cut_first_sep_unique {sep x a b a' b' : List α}
    (h : x = a ++ sep ++ b) (h' : x = a' ++ sep ++ b')
    (ha : ∀ k, k < a.length → ¬ sep <+: x.drop k) (ha' : ∀ k, k < a'.length → ¬ sep <+: x.drop k) :
    a = a' ∧ b = b' := by
  have key : a.length = a'.length := by
    have e1 : sep <+: x.drop a.length := by rw [h]; simp [List.append_assoc]
    have e2 : sep <+: x.drop a'.length := by rw [h']; simp [List.append_assoc]
    rcases Nat.lt_trichotomy a.length a'.length with hlt | heq | hgt
    · exact (ha' _ hlt e1).elim
    · exact heq
    · exact (ha _ hgt e2).elim
  have := List.append_inj (by rw [← List.append_assoc, ← List.append_assoc, ← h, ← h'] : a ++ (sep ++ b) = a' ++ (sep ++ b')) key
  exact ⟨this.1, List.append_cancel_left this.2⟩

/-- Pieces joined with a single separator `c`, no piece contains `c`, at least one piece. -/
theorem join_unique {c : α} {y z : List (List α)} (hy : y ≠ []) (hz : z ≠ [])
    (ny : ∀ p ∈ y, c ∉ p) (nz : ∀ p ∈ z, c ∉ p)
    (h : List.intercalate [c] y = List.intercalate [c] z) : y = z := by
  induction y generalizing z with
  | nil => exact absurd rfl hy
  | cons p ys ih =>
    cases z with
    | nil => exact absurd rfl hz
    | cons q zs =>
      cases ys with
      | nil =>
        cases zs with
        | nil => simpa using h
        | cons q' zs' =>
          rw [List.intercalate_singleton, List.intercalate_cons_cons] at h
          exact absurd (by rw [h]; simp) (ny p (by simp))
      | cons p' ys' =>
        cases zs with
        | nil =>
          rw [List.intercalate_singleton, List.intercalate_cons_cons] at h
          exact absurd (by rw [← h]; simp) (nz q (by simp))
        | cons q' zs' =>
          rw [List.intercalate_cons_cons, List.intercalate_cons_cons] at h
          have h' : p ++ c :: List.intercalate [c] (p' :: ys') =
              q ++ c :: List.intercalate [c] (q' :: zs') := by simpa using h
          have := cut_first_unique h' (ny p (by simp)) (nz q (by simp))
          rw [this.1, ih (by simp) (by simp) (fun r hr => ny r (by simp [hr]))
            (fun r hr => nz r (by simp [hr])) this.2]

/-! ## 5. Option -/

/-- Same "is it none?", and the same value when both are `some`. -/
theorem option_unique {y z : Option β} (hn : y = none ↔ z = none)
    (hs : ∀ a b, y = some a → z = some b → a = b) : y = z := by
  cases y <;> cases z <;> simp_all

/-! ## 6. Numbers -/

/-- The least number with a property. -/
theorem least_unique {P : Nat → Prop} {y z : Nat} (hy : P y) (ly : ∀ m, m < y → ¬ P m)
    (hz : P z) (lz : ∀ m, m < z → ¬ P m) : y = z := by
  rcases Nat.lt_trichotomy y z with h | h | h
  · exact (lz y h hy).elim
  · exact h
  · exact (ly z h hz).elim

/-- The greatest number with a property. -/
theorem greatest_unique {P : Nat → Prop} {y z : Nat} (hy : P y) (gy : ∀ m, P m → m ≤ y)
    (hz : P z) (gz : ∀ m, P m → m ≤ z) : y = z := by
  have := gy z hz
  have := gz y hy
  omega

/-- `f y ≤ x < f (y+1)` for a rising `f`: floor of a square root, a logarithm, a quotient. -/
theorem bracket_unique {f : Nat → Nat} (mono : ∀ a b, a ≤ b → f a ≤ f b) {x y z : Nat}
    (hy : f y ≤ x) (hy' : x < f (y + 1)) (hz : f z ≤ x) (hz' : x < f (z + 1)) : y = z := by
  rcases Nat.lt_trichotomy y z with h | h | h
  · have := mono (y + 1) z h; omega
  · exact h
  · have := mono (z + 1) y h; omega

/-- Quotient and remainder. -/
theorem divmod_unique {d q r q' r' : Nat} (h : q * d + r = q' * d + r') (hr : r < d) (hr' : r' < d) :
    q = q' ∧ r = r' := by
  have e1 : (q * d + r) / d = q := by rw [Nat.mul_comm, Nat.mul_add_div (by omega), Nat.div_eq_of_lt hr]; rfl
  have e2 : (q' * d + r') / d = q' := by rw [Nat.mul_comm, Nat.mul_add_div (by omega), Nat.div_eq_of_lt hr']; rfl
  have : q = q' := by rw [← e1, ← e2, h]
  subst this; omega


theorem sum_le_mul {m : Nat} {l : List Nat} (h : ∀ c, c ∈ l → c ≤ m) : l.sum ≤ m * l.length := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have h1 := h a (by simp)
    have h2 := ih (fun c hc => h c (by simp [hc]))
    simp only [List.length_cons, List.sum_cons, Nat.mul_succ]
    omega

theorem mul_le_sum {m : Nat} {l : List Nat} (h : ∀ c, c ∈ l → m ≤ c) : m * l.length ≤ l.sum := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have h1 := h a (by simp)
    have h2 := ih (fun c hc => h c (by simp [hc]))
    simp only [List.length_cons, List.sum_cons, Nat.mul_succ]
    omega

/-- A fair split: biggest first, no part more than 1 above another, fixed count and total. -/
theorem balanced_unique {y z : List Nat}
    (sy : y.Pairwise (· ≥ ·)) (ky : ∀ a ∈ y, ∀ b ∈ y, a ≤ b + 1)
    (sz : z.Pairwise (· ≥ ·)) (kz : ∀ a ∈ z, ∀ b ∈ z, a ≤ b + 1)
    (hl : y.length = z.length) (hs : y.sum = z.sum) : y = z := by
  induction y generalizing z with
  | nil => cases z with
    | nil => rfl
    | cons b z => simp at hl
  | cons a y ih =>
    cases z with
    | nil => simp at hl
    | cons b z =>
      rw [List.pairwise_cons] at sy sz
      have hl' : y.length = z.length := by simpa using hl
      simp only [List.sum_cons] at hs
      have hab : a = b := by
        rcases Nat.lt_trichotomy a b with h | h | h
        · have h1 := sum_le_mul (m := a) (l := y) (fun c hc => sy.1 c hc)
          have h2 := mul_le_sum (m := a) (l := z) (fun c hc => by
            have := kz b (by simp) c (by simp [hc]); omega)
          rw [hl'] at h1; omega
        · exact h
        · have h1 := sum_le_mul (m := b) (l := z) (fun c hc => sz.1 c hc)
          have h2 := mul_le_sum (m := b) (l := y) (fun c hc => by
            have := ky a (by simp) c (by simp [hc]); omega)
          rw [hl'] at h2; omega
      subst hab
      rw [ih sy.2 (fun a ha b hb => ky a (by simp [ha]) b (by simp [hb])) sz.2
        (fun a ha b hb => kz a (by simp [ha]) b (by simp [hb])) hl' (by omega)]

/-! ## 7. Run lengths -/

/-- Undo a run-length list: `[(a, 2), (b, 1)]` gives `[a, a, b]`. -/
def expand (y : List (α × Nat)) : List α := y.flatMap (fun p => List.replicate p.2 p.1)

/-- The run-length list of `l`. -/
def runs [DecidableEq α] : List α → List (α × Nat)
  | [] => []
  | a :: l =>
    match runs l with
    | [] => [(a, 1)]
    | (b, n) :: r => if a = b then (b, n + 1) :: r else (a, 1) :: (b, n) :: r

theorem runs_expand [DecidableEq α] {y : List (α × Nat)} (pos : ∀ p ∈ y, 0 < p.2)
    (dif : ∀ pq ∈ y.zip y.tail, pq.1.1 ≠ pq.2.1) : runs (expand y) = y := by
  induction y with
  | nil => rfl
  | cons p ys ih =>
    obtain ⟨a, n⟩ := p
    have ih' : runs (expand ys) = ys := ih (fun p hp => pos p (by simp [hp])) (fun pq hpq => dif pq (by
      cases ys with
      | nil => simp at hpq
      | cons q r => simp only [List.tail_cons, List.zip_cons_cons, List.mem_cons]; exact Or.inr hpq))
    have hn : 0 < n := pos (a, n) (by simp)
    have key : ∀ k, runs (List.replicate (k + 1) a ++ expand ys) = (a, k + 1) :: ys := by
      intro k
      induction k with
      | zero =>
        show runs (a :: expand ys) = _
        cases ys with
        | nil => rfl
        | cons q r =>
          obtain ⟨b, m⟩ := q
          have hab : a ≠ b := dif ((a, n), (b, m)) (by simp)
          simp only [runs]
          rw [ih']; simp [hab]
      | succ k ihk =>
        show runs (a :: (List.replicate (k + 1) a ++ expand ys)) = _
        simp only [runs]
        rw [ihk]; simp
    obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
    exact key k

/-- Run-length lists with positive counts and differing neighbours: same expansion, same list. -/
theorem runs_unique [DecidableEq α] {y z : List (α × Nat)}
    (py : ∀ p ∈ y, 0 < p.2) (dy : ∀ pq ∈ y.zip y.tail, pq.1.1 ≠ pq.2.1)
    (pz : ∀ p ∈ z, 0 < p.2) (dz : ∀ pq ∈ z.zip z.tail, pq.1.1 ≠ pq.2.1)
    (h : expand y = expand z) : y = z := by
  have := congrArg runs h
  rwa [runs_expand py dy, runs_expand pz dz] at this
/-! ## 8. Finishing a side goal -/

set_option hygiene false in
/-! ## 9. The finite middle step:
`∀ x ∈ Kit.listsUpTo vals n, ∀ y ∈ Kit.listsUpTo vals m, Spec x y → y = impl x := by decide +kernel` -/

/-- Every list of length at most `n` with items from `vals`. -/
def listsUpTo (vals : List α) : Nat → List (List α)
  | 0 => [[]]
  | n + 1 => [] :: (listsUpTo vals n).flatMap (fun l => vals.map (· :: l))

end Kit

theorem spec_cons_eq_airtight (c : Char) (cs y : Out)
    (hlen : y.length = cs.length + 1) (htail : y.drop 1 = cs)
    (hfirst : Spec.first (c :: cs) y) :
    y = impl (c :: cs) := by
  unfold Spec.first at hfirst
  cases y with
  | nil =>
      simp only [List.length_nil] at hlen
      omega
  | cons d ds =>
      simp at htail
      subst ds
      have hc_mem : c ∈ (c :: cs).take 1 := by simp
      have hfirst_c := hfirst c hc_mem
      by_cases hu : 65 ≤ c.toNat ∧ c.toNat ≤ 90
      · have hd : d = Char.ofNat (c.toNat + 32) := by
          have hopt : (d :: cs)[0]? = some (Char.ofNat (c.toNat + 32)) := by
            rcases hfirst_c with hcap | hnotcap
            · rcases hcap with ⟨_, _, hopt⟩
              exact hopt
            · exact False.elim (hnotcap.1 hu)
          simpa using hopt
        simp [impl, hu, hd]
      · have hd : d = c := by
          have hopt : (d :: cs)[0]? = some c := by
            rcases hfirst_c with hcap | hnotcap
            · rcases hcap with ⟨h65, h90, _⟩
              exact False.elim (hu ⟨h65, h90⟩)
            · exact hnotcap.2
          simpa using hopt
        simp [impl, hu, hd]

theorem spec_unique_airtight (x : In) (y z : Out) (hy : Spec x y) (hz : Spec x z) : y = z := by
  unfold Spec at hy hz
  cases x with
  | nil =>
      have hy_len : y.length = 0 := by simpa [Spec.length] using hy.1
      have hz_len : z.length = 0 := by simpa [Spec.length] using hz.1
      cases y with
      | nil =>
          cases z with
          | nil => rfl
          | cons a as =>
              exfalso
              have hz_pos : 0 < (a :: as).length := by simp
              omega
      | cons a as =>
          exfalso
          have hy_pos : 0 < (a :: as).length := by simp
          omega
  | cons c cs =>
      have hy_len : y.length = cs.length + 1 := by simpa [Spec.length] using hy.1
      have hz_len : z.length = cs.length + 1 := by simpa [Spec.length] using hz.1
      have hy_tail : y.drop 1 = cs := by simpa [Spec.tail] using hy.2.1
      have hz_tail : z.drop 1 = cs := by simpa [Spec.tail] using hz.2.1
      have hy_first : Spec.first (c :: cs) y := hy.2.2
      have hz_first : Spec.first (c :: cs) z := hz.2.2
      have hy_eq : y = impl (c :: cs) := spec_cons_eq_airtight c cs y hy_len hy_tail hy_first
      have hz_eq : z = impl (c :: cs) := spec_cons_eq_airtight c cs z hz_len hz_tail hz_first
      exact hy_eq.trans hz_eq.symm

theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := by
  intro x y hv hSpec
  have hImpl : Spec x (impl x) := meets x hv
  exact spec_unique_airtight x y (impl x) hSpec hImpl
