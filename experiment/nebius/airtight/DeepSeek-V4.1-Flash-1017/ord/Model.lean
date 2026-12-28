import Task
def impl (x : In) : Out :=
  match x with
  | [] => 0
  | c :: _ => Char.toNat c

/-- The answer is the Unicode code point number of the first character. -/
def Spec.first_character_code (x : In) (y : Out) : Prop :=
  y = Char.toNat (x[0]!)

def Spec (x : In) (y : Out) : Prop :=
  Spec.first_character_code x y

set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.first_character_code x y) := by
  unfold Spec.first_character_code; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.first_character_code"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec"

theorem auto_Spec_first_character_code : ∀ x : In, valid x = true → Spec.first_character_code x (impl x) := by
  intro x hv; all_goals (first | (simp_all [impl, Spec.first_character_code, Spec, valid]; done) | (simp_all [impl, Spec.first_character_code, Spec, valid] <;> omega) | (simp_all [impl, Spec.first_character_code, Spec, valid] <;> grind [impl]) | grind [impl] | grind | omega | (simp_all [impl, Spec.first_character_code, Spec, valid, List.perm_iff_count]; done) | (simp_all [impl, Spec.first_character_code, Spec, valid, List.perm_iff_count] <;> grind [impl]))
theorem meets_first_character_code : ∀ x : In, valid x = true → Spec.first_character_code x (impl x) := auto_Spec_first_character_code
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro x hx
  unfold Spec
  exact meets_first_character_code x hx
