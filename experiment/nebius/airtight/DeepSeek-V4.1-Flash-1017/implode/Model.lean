import Task
def joinWith (sep : List Char) : List (List Char) -> List Char
  | [] => []
  | p :: rest =>
      p ++ (match rest with
            | [] => []
            | _ => sep ++ joinWith sep rest)

def impl (x : In) : Out := joinWith x.1 x.2

def separatedLength (sep : List Char) : List (List Char) -> Nat
  | [] => 0
  | p :: rest =>
      p.length +
        (match rest with
         | [] => 0
         | _ => sep.length + separatedLength sep rest)

def charAtSeparated (sep : List Char) : List (List Char) -> Nat -> Option Char
  | [], _ => none
  | p :: rest, i =>
      if i < p.length then p[i]?
      else
        match rest with
        | [] => none
        | _ =>
            let j := i - p.length
            if j < sep.length then sep[j]?
            else charAtSeparated sep rest (j - sep.length)

/-- The answer has the length obtained from the pieces and separators. -/
def Spec.length_ok (x : In) (y : Out) : Prop :=
  y.length = separatedLength x.1 x.2

/-- Every character of the answer agrees with the character at the same position in the pieces joined by the separator. -/
def Spec.chars_ok (x : In) (y : Out) : Prop :=
  ∀ i, i < y.length → charAtSeparated x.1 x.2 i = y[i]?

def Spec (x : In) (y : Out) : Prop :=
  Spec.length_ok x y ∧ Spec.chars_ok x y

set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.length_ok x y) := by
  unfold Spec.length_ok; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.length_ok"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.chars_ok x y) := by
  unfold Spec.chars_ok; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.chars_ok"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec"

theorem auto_Spec_length_ok : ∀ x : In, valid x = true → Spec.length_ok x (impl x) := by
  intro x hv; rcases x with ⟨x1, x2⟩; induction x2 generalizing x1 <;> all_goals (first | (simp_all [impl, Spec.length_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]; done) | (simp_all [impl, Spec.length_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] <;> omega) | (simp_all [impl, Spec.length_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] <;> grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]) | grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] | grind | omega | (simp_all [impl, Spec.length_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated, List.perm_iff_count]; done) | (simp_all [impl, Spec.length_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated, List.perm_iff_count] <;> grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]))
theorem meets_length_ok : ∀ x : In, Spec.length_ok x (impl x) := fun x => auto_Spec_length_ok x rfl
theorem auto_Spec_chars_ok : ∀ x : In, valid x = true → Spec.chars_ok x (impl x) := by
  intro x hv; rcases x with ⟨x1, x2⟩; induction x2 generalizing x1 <;> all_goals (first | (simp_all [impl, Spec.chars_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]; done) | (simp_all [impl, Spec.chars_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] <;> omega) | (simp_all [impl, Spec.chars_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] <;> grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]) | grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated] | grind | omega | (simp_all [impl, Spec.chars_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated, List.perm_iff_count]; done) | (simp_all [impl, Spec.chars_ok, Spec, valid, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated, List.perm_iff_count] <;> grind [impl, _root_.joinWith, _root_.separatedLength, _root_.charAtSeparated]))
theorem meets_chars_ok : ∀ x : In, Spec.chars_ok x (impl x) := fun x => auto_Spec_chars_ok x rfl
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro x hx
  unfold Spec
  exact ⟨meets_length_ok x, meets_chars_ok x⟩
