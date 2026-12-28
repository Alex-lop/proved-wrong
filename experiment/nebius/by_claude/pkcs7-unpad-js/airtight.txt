import Model

/-! Written by Claude on 28 December 2026, outside the published plan. -/

theorem airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := by
  intro x y hv h
  have m := meets x hv
  unfold Spec at h m
  obtain ⟨a1, a2, a3⟩ := h
  obtain ⟨b1, b2, b3⟩ := m
  unfold Spec.none_for_forbidden_pad at a1 b1
  unfold Spec.some_for_valid_pad at a2 b2
  unfold Spec.none_for_bad_pad at a3 b3
  by_cases c : (x[15]!).toNat = 0 ∨ (x[15]!).toNat > 15
  · rw [a1 c, b1 c]
  · have r1 : 1 ≤ (x[15]!).toNat := by omega
    have r2 : (x[15]!).toNat ≤ 15 := by omega
    by_cases d : ∀ i, i < (x[15]!).toNat → x[(16 - (x[15]!).toNat) + i]? = some (x[15]!)
    · rw [a2 ⟨r1, r2, d⟩, b2 ⟨r1, r2, d⟩]
    · obtain ⟨i, hi⟩ := Classical.not_forall.1 d
      have e := Classical.not_imp.1 hi
      rw [a3 ⟨r1, r2, i, e⟩, b3 ⟨r1, r2, i, e⟩]
