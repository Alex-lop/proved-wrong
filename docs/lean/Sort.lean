/- Insertion sort, and a proof that the result is sorted. Written by Claude. What did we forget to say?
   python3 -m proved_wrong attack docs/lean/Sort.lean -/

def place (a : Nat) : List Nat → List Nat
  | [] => [a]
  | b :: l => if a ≤ b then a :: b :: l else b :: place a l

def isort : List Nat → List Nat
  | [] => []
  | a :: l => place a (isort l)

theorem mem_place {a x : Nat} {l : List Nat} (h : x ∈ place a l) : x = a ∨ x ∈ l := by
  induction l with
  | nil => simpa [place] using h
  | cons b l ih =>
    unfold place at h
    split at h
    · simpa using h
    · rcases List.mem_cons.1 h with rfl | h
      · simp
      · rcases ih h with h | h <;> simp [h]

theorem place_sorted {a : Nat} {l : List Nat} (h : l.Pairwise (· ≤ ·)) : (place a l).Pairwise (· ≤ ·) := by
  induction l with
  | nil => simp [place]
  | cons b l ih =>
    have ⟨hb, hl⟩ := List.pairwise_cons.1 h
    unfold place
    split
    · rename_i hab
      refine List.pairwise_cons.2 ⟨fun x hx => ?_, h⟩
      rcases List.mem_cons.1 hx with rfl | hx
      · exact hab
      · exact Nat.le_trans hab (hb x hx)
    · rename_i hab
      refine List.pairwise_cons.2 ⟨fun x hx => ?_, ih hl⟩
      rcases mem_place hx with rfl | hx
      · omega
      · exact hb x hx

theorem isort_sorted (xs : List Nat) : (isort xs).Pairwise (· ≤ ·) := by
  induction xs with
  | nil => simp [isort]
  | cons a l ih => exact place_sorted ih
