/- hex2bin: "Decodes a string of hexadecimal digits, two per byte, and returns the bytes as a string, or false on failure." The spec and the program are from DeepSeek V4 Pro on Nebius Token Factory, unchanged. No proof was asked for.
   The lines under "Ours" are ours. They check what the spec says about four answers for an empty text. -/
abbrev In := List Char
abbrev Out := Option (List Char)
def valid (x : In) : Bool := decide (x.length ≤ 131072)

def isHexDigit (c : Char) : Bool :=
  c = '0' || c = '1' || c = '2' || c = '3' || c = '4' ||
  c = '5' || c = '6' || c = '7' || c = '8' || c = '9' ||
  c = 'a' || c = 'b' || c = 'c' || c = 'd' || c = 'e' || c = 'f' ||
  c = 'A' || c = 'B' || c = 'C' || c = 'D' || c = 'E' || c = 'F'

def hexDigitValue (c : Char) : Nat :=
  if c = '0' then 0 else
  if c = '1' then 1 else
  if c = '2' then 2 else
  if c = '3' then 3 else
  if c = '4' then 4 else
  if c = '5' then 5 else
  if c = '6' then 6 else
  if c = '7' then 7 else
  if c = '8' then 8 else
  if c = '9' then 9 else
  if c = 'a' || c = 'A' then 10 else
  if c = 'b' || c = 'B' then 11 else
  if c = 'c' || c = 'C' then 12 else
  if c = 'd' || c = 'D' then 13 else
  if c = 'e' || c = 'E' then 14 else
  if c = 'f' || c = 'F' then 15 else
  0

def validHexList (x : In) : Bool :=
  decide (x.length % 2 = 0) && x.all isHexDigit

def impl (x : In) : Out :=
  match x with
  | [] => some []
  | c1 :: c2 :: rest =>
      if isHexDigit c1 && isHexDigit c2 then
        match impl rest with
        | some out => some (Char.ofNat (16 * hexDigitValue c1 + hexDigitValue c2) :: out)
        | none => none
      else none
  | _ => none

def getOut (y : Out) : List Char :=
  match y with
  | some l => l
  | none => []

/-- If the input is not a valid even-length hex string, the answer must be none. -/
def Spec.invalid_none (x : In) (y : Out) : Prop :=
  validHexList x = false → y = none

/-- If the input is valid, the answer must be a some list whose length is half the input length. -/
def Spec.some_length (x : In) (y : Out) : Prop :=
  validHexList x = true → (getOut y).length = x.length / 2

/-- If the input is valid, each byte must correspond to the pair of hex digits. -/
def Spec.some_bytes_correct (x : In) (y : Out) : Prop :=
  validHexList x = true →
    ∀ i, i < x.length / 2 →
      (getOut y)[i]? = some (Char.ofNat (16 * hexDigitValue (x[2*i]?.getD (Char.ofNat 0)) + hexDigitValue (x[2*i+1]?.getD (Char.ofNat 0))))

def Spec (x : In) (y : Out) : Prop :=
  Spec.invalid_none x y ∧ Spec.some_length x y ∧ Spec.some_bytes_correct x y

set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.invalid_none x y) := by
  unfold Spec.invalid_none; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.invalid_none"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.some_length x y) := by
  unfold Spec.some_length; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.some_length"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance (x : In) (y : Out) : Decidable (Spec.some_bytes_correct x y) := by
  unfold Spec.some_bytes_correct; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec.some_bytes_correct"
set_option synthInstance.maxHeartbeats 200000 in
set_option synthInstance.maxSize 2000 in
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by
  unfold Spec; first | infer_instance | (dsimp only; infer_instance) | (split <;> infer_instance) | (dsimp only; repeat' (first | infer_instance | apply instDecidableAnd | apply instDecidableOr | apply instDecidableForall | (refine @Nat.decidableBallLT _ _ (fun _ _ => ?_)) | split)) | fail "cannot decide Spec"

/- Ours. -/
theorem whole_0 : Spec [] (some []) := by decide
theorem invalid_none_0 : Spec.invalid_none [] (some []) := by decide
theorem some_length_0 : Spec.some_length [] (some []) := by decide
theorem some_bytes_correct_0 : Spec.some_bytes_correct [] (some []) := by decide
theorem whole_1 : Spec [] (none) := by decide
theorem invalid_none_1 : Spec.invalid_none [] (none) := by decide
theorem some_length_1 : Spec.some_length [] (none) := by decide
theorem some_bytes_correct_1 : Spec.some_bytes_correct [] (none) := by decide
theorem whole_2 : ¬ Spec [] (some [Char.ofNat 0]) := by decide
theorem invalid_none_2 : Spec.invalid_none [] (some [Char.ofNat 0]) := by decide
theorem some_length_2 : ¬ Spec.some_length [] (some [Char.ofNat 0]) := by decide
theorem some_bytes_correct_2 : Spec.some_bytes_correct [] (some [Char.ofNat 0]) := by decide
theorem whole_3 : ¬ Spec [] (some ['A']) := by decide
theorem invalid_none_3 : Spec.invalid_none [] (some ['A']) := by decide
theorem some_length_3 : ¬ Spec.some_length [] (some ['A']) := by decide
theorem some_bytes_correct_3 : Spec.some_bytes_correct [] (some ['A']) := by decide
theorem original : impl [] = some [] := by decide

#print axioms whole_0
#print axioms whole_1
#print axioms whole_2
#print axioms whole_3
#print axioms invalid_none_0
#print axioms some_length_0
#print axioms some_bytes_correct_0
#print axioms invalid_none_1
#print axioms some_length_1
#print axioms some_bytes_correct_1
#print axioms invalid_none_2
#print axioms some_length_2
#print axioms some_bytes_correct_2
#print axioms invalid_none_3
#print axioms some_length_3
#print axioms some_bytes_correct_3
#print axioms original
