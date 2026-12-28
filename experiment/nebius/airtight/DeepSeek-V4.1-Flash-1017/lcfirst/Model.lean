import Task
def impl (x : In) : Out :=
  match x with
  | [] => []
  | c :: cs =>
      if 65 ≤ c.toNat ∧ c.toNat ≤ 90 then
        Char.ofNat (c.toNat + 32) :: cs
      else
        c :: cs

/-- The answer has the same length as the input. -/
def Spec.length (x : In) (y : Out) : Prop := y.length = x.length

/-- The answer keeps every character after the first the same. -/
def Spec.tail (x : In) (y : Out) : Prop := y.drop 1 = x.drop 1

/-- The first character is lowercased exactly when it is an ASCII capital letter. -/
def Spec.first (x : In) (y : Out) : Prop :=
  ∀ c ∈ x.take 1,
    ((65 ≤ c.toNat ∧ c.toNat ≤ 90 ∧ y[0]? = some (Char.ofNat (c.toNat + 32))) ∨
     (¬ (65 ≤ c.toNat ∧ c.toNat ≤ 90) ∧ y[0]? = some c))

def Spec (x : In) (y : Out) : Prop :=
  Spec.length x y ∧ Spec.tail x y ∧ Spec.first x y

set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.length x y) := by
  unfold Spec.length; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.length"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.tail x y) := by
  unfold Spec.tail; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.tail"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.first x y) := by
  unfold Spec.first; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.first"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec"

@[simp] theorem auto_impl_0 : ∀ a0, (impl a0).length = a0.length := by
  first
  | (intro a0; fun_induction impl <;> intros <;> all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
  | (intro a0; induction a0 <;> intros <;> all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
  | (intros; all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
@[simp] theorem auto_impl_3 : ∀ a0, (impl a0).length ≤ a0.length := by
  first
  | (intro a0; fun_induction impl <;> intros <;> all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
  | (intro a0; induction a0 <;> intros <;> all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
  | (intros; all_goals (first | (simp_all [impl]; done) | (simp_all [impl] <;> omega) | omega | (simp_all [impl] <;> grind [impl]) | grind [impl] | (simp_all [impl, List.perm_iff_count]; done)))
theorem auto_Spec_length : ∀ x : In, valid x = true → Spec.length x (impl x) := by
  intro x hv; simp only [Spec.length]; grind [impl, auto_impl_0, auto_impl_3]
theorem meets_length : ∀ x : In, valid x = true → Spec.length x (impl x) := auto_Spec_length
theorem auto_Spec_tail : ∀ x : In, valid x = true → Spec.tail x (impl x) := by
  intro x hv; all_goals (first | (simp_all [impl, Spec.tail, Spec, valid]; done) | (simp_all [impl, Spec.tail, Spec, valid] <;> omega) | (simp_all [impl, Spec.tail, Spec, valid] <;> grind [impl, auto_impl_0, auto_impl_3]) | grind [impl, auto_impl_0, auto_impl_3] | grind | omega | (simp_all [impl, Spec.tail, Spec, valid, List.perm_iff_count]; done) | (simp_all [impl, Spec.tail, Spec, valid, List.perm_iff_count] <;> grind [impl, auto_impl_0, auto_impl_3]))
theorem meets_tail : ∀ x : In, valid x = true → Spec.tail x (impl x) := auto_Spec_tail
theorem auto_Spec_first : ∀ x : In, valid x = true → Spec.first x (impl x) := by
  intro x hv; all_goals (first | (simp_all [impl, Spec.first, Spec, valid]; done) | (simp_all [impl, Spec.first, Spec, valid] <;> omega) | (simp_all [impl, Spec.first, Spec, valid] <;> grind [impl, auto_impl_0, auto_impl_3]) | grind [impl, auto_impl_0, auto_impl_3] | grind | omega | (simp_all [impl, Spec.first, Spec, valid, List.perm_iff_count]; done) | (simp_all [impl, Spec.first, Spec, valid, List.perm_iff_count] <;> grind [impl, auto_impl_0, auto_impl_3]))
theorem meets_first : ∀ x : In, valid x = true → Spec.first x (impl x) := auto_Spec_first
theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro x hx
  unfold Spec
  exact ⟨meets_length x hx, meets_tail x hx, meets_first x hx⟩
