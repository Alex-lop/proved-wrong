import Task
def allBytesEq (l : List UInt8) (p : UInt8) : Bool :=
  match l with
  | [] => true
  | b :: bs => (b == p) && allBytesEq bs p

def impl (x : In) : Out :=
  let p := x[15]!
  if p.toNat = 0 then
    none
  else if p.toNat > 15 then
    none
  else
    let n := 16 - p.toNat
    if allBytesEq (List.drop n x) p = true then
      some (List.take n x)
    else
      none

/-- If the last byte is zero or greater than fifteen, the result is none. -/
def Spec.none_for_forbidden_pad (x : In) (y : Out) : Prop :=
  ((x[15]!).toNat = 0 ∨ (x[15]!).toNat > 15) → y = none

/-- If the last byte is between one and fifteen and the final bytes all equal it, the result is the initial segment excluding them. -/
def Spec.some_for_valid_pad (x : In) (y : Out) : Prop :=
  (1 ≤ (x[15]!).toNat ∧ (x[15]!).toNat ≤ 15 ∧
    (∀ i, i < (x[15]!).toNat → x[(16 - (x[15]!).toNat) + i]? = some (x[15]!))) →
    y = some (List.take (16 - (x[15]!).toNat) x)

/-- If the last byte is between one and fifteen and some final byte differs, the result is none. -/
def Spec.none_for_bad_pad (x : In) (y : Out) : Prop :=
  (1 ≤ (x[15]!).toNat ∧ (x[15]!).toNat ≤ 15 ∧
    (∃ i, i < (x[15]!).toNat ∧ ¬ (x[(16 - (x[15]!).toNat) + i]? = some (x[15]!)))) →
    y = none

def Spec (x : In) (y : Out) : Prop :=
  Spec.none_for_forbidden_pad x y ∧
  Spec.some_for_valid_pad x y ∧
  Spec.none_for_bad_pad x y

set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.none_for_forbidden_pad x y) := by
  unfold Spec.none_for_forbidden_pad; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.none_for_forbidden_pad"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.some_for_valid_pad x y) := by
  unfold Spec.some_for_valid_pad; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.some_for_valid_pad"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.none_for_bad_pad x y) := by
  unfold Spec.none_for_bad_pad; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.none_for_bad_pad"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec"

/-! Everything above is the model's own text, unchanged. Everything below was written by Claude on 28 December 2026, outside the published plan. -/

theorem allBytesEq_iff (l : List UInt8) (p : UInt8) : allBytesEq l p = true ↔ ∀ b ∈ l, b = p := by
  induction l with
  | nil => simp [allBytesEq]
  | cons b bs ih => simp [allBytesEq, ih]

theorem meets_forbidden (x : In) : Spec.none_for_forbidden_pad x (impl x) := by
  unfold Spec.none_for_forbidden_pad; intro h
  unfold impl; dsimp only
  by_cases h0 : (x[15]!).toNat = 0
  · rw [if_pos h0]
  · have h1 : (x[15]!).toNat > 15 := by omega
    rw [if_neg h0, if_pos h1]

theorem meets_valid (x : In) (hl : x.length = 16) : Spec.some_for_valid_pad x (impl x) := by
  unfold Spec.some_for_valid_pad; rintro ⟨h1, h2, h3⟩
  have h0 : ¬ (x[15]!).toNat = 0 := by omega
  have h4 : ¬ (x[15]!).toNat > 15 := by omega
  have ha : allBytesEq (List.drop (16 - (x[15]!).toNat) x) (x[15]!) = true := by
    rw [allBytesEq_iff]; intro b hb
    obtain ⟨i, hi, rfl⟩ := List.getElem_of_mem hb
    have hi' := hi; rw [List.length_drop] at hi'
    have h5 := h3 i (by omega)
    rw [List.getElem?_eq_getElem (by omega)] at h5
    rw [List.getElem_drop]; exact Option.some.inj h5
  unfold impl; dsimp only
  rw [if_neg h0, if_neg h4, if_pos ha]

theorem meets_bad (x : In) (hl : x.length = 16) : Spec.none_for_bad_pad x (impl x) := by
  unfold Spec.none_for_bad_pad; rintro ⟨h1, h2, i, hi, hne⟩
  have h0 : ¬ (x[15]!).toNat = 0 := by omega
  have h4 : ¬ (x[15]!).toNat > 15 := by omega
  have ha : ¬ allBytesEq (List.drop (16 - (x[15]!).toNat) x) (x[15]!) = true := by
    rw [allBytesEq_iff]; intro hall
    have hlt : (16 - (x[15]!).toNat) + i < x.length := by omega
    have hm : x[(16 - (x[15]!).toNat) + i] ∈ List.drop (16 - (x[15]!).toNat) x :=
      List.mem_iff_getElem.2 ⟨i, by rw [List.length_drop]; omega, by rw [List.getElem_drop]⟩
    exact hne (by rw [List.getElem?_eq_getElem hlt, hall _ hm])
  unfold impl; dsimp only
  rw [if_neg h0, if_neg h4, if_neg ha]

theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro x hv
  have hl : x.length = 16 := by simpa [valid] using hv
  unfold Spec
  exact ⟨meets_forbidden x, meets_valid x hl, meets_bad x hl⟩
