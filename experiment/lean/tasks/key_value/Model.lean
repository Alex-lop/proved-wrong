import Task
-- "key=value" cut at the first '='; none when there is no '='.
-- Written by Claude to test the checker. Not a model's work, not a result.
def cut : List Char → Option (List Char × List Char)
  | [] => none
  | c :: r => if c = '=' then some ([], r) else (cut r).map fun p => (c :: p.1, p.2)
def impl (x : In) : Out := cut x

def Spec.rebuilds (x : In) (y : Out) : Prop := ∀ p, y = some p → x = p.1 ++ '=' :: p.2
def Spec.key_has_no_equals (_ : In) (y : Out) : Prop := ∀ p, y = some p → '=' ∉ p.1
def Spec.none_only_without_equals (x : In) (y : Out) : Prop := y = none ↔ '=' ∉ x
def Spec (x : In) (y : Out) : Prop :=
  Spec.rebuilds x y ∧ Spec.key_has_no_equals x y ∧ Spec.none_only_without_equals x y

instance (x : In) (y : Out) : Decidable (Spec.rebuilds x y) := by unfold Spec.rebuilds; cases y <;> simp <;> infer_instance
instance (x : In) (y : Out) : Decidable (Spec.key_has_no_equals x y) := by
  unfold Spec.key_has_no_equals; cases y <;> simp <;> infer_instance
instance (x : In) (y : Out) : Decidable (Spec.none_only_without_equals x y) := by
  unfold Spec.none_only_without_equals; infer_instance
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance

theorem meets : ∀ x : In, valid x = true → Spec x (impl x) := by
  intro (x : List Char) hv
  clear hv
  have key : (∀ p, cut x = some p → x = p.1 ++ '=' :: p.2 ∧ '=' ∉ p.1) ∧ (cut x = none ↔ '=' ∉ x) := by
    induction x with
    | nil => simp [cut]
    | cons c r ih =>
      by_cases h : c = '='
      · subst h; constructor
        · intro p hp; simp [cut] at hp; subst hp; simp
        · simp [cut]
      · have h' : ¬ '=' = c := fun e => h e.symm
        cases hc : cut r with
        | none => simp_all [cut]
        | some q =>
          have := ih.1 q hc
          constructor
          · intro p hp; simp [cut, h, hc] at hp; subst hp
            exact ⟨by simp only [List.cons_append]; rw [← this.1], by simp [this.2, h']⟩
          · have hm : '=' ∈ r := by rw [this.1]; simp
            simp [cut, h, hc, hm]
  exact ⟨fun p h => (key.1 p h).1, fun p h => (key.1 p h).2, key.2⟩
