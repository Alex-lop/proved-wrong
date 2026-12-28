/- Runs the model's compiled Spec on many pairs. Hints only: this process runs the model's code.
   stdin: one JSON object per line, {"x":..,"y":..}. stdout: one JSON object per line. -/
import Model
import Lean.Data.Json
open Lean (Json)

class Wire (α : Type) where
  dec : Json → Except String α
  enc : α → Json
instance : Wire Nat := ⟨(·.getNat?), fun n => .num n⟩
instance : Wire Int := ⟨(·.getInt?), fun n => .num n⟩
instance : Wire Bool := ⟨(·.getBool?), .bool⟩
instance : Wire Unit := ⟨fun _ => .ok (), fun _ => .null⟩
instance : Wire String := ⟨(·.getStr?), .str⟩
instance : Wire Char := ⟨fun j => do
  match (← j.getStr?).toList with | [c] => pure c | _ => throw "not one character", fun c => .str c.toString⟩
instance : Wire UInt8 := ⟨fun j => do
  let n ← j.getNat?; if n < 256 then pure n.toUInt8 else throw "not a byte", fun b => .num b.toNat⟩
instance {α} [Wire α] : Wire (Array α) := ⟨fun j => do (← j.getArr?).mapM Wire.dec, fun a => .arr (a.map Wire.enc)⟩
instance {α} [Wire α] : Wire (List α) :=
  ⟨fun j => do (← j.getArr?).toList.mapM Wire.dec, fun a => .arr (a.map Wire.enc).toArray⟩
instance {α} [Wire α] : Wire (Option α) := ⟨fun j => match j with
  | .null => pure none | _ => do pure (some (← Wire.dec (← j.getObjVal? "some"))),
  fun | none => .null | some a => .mkObj [("some", Wire.enc a)]⟩
instance {α β} [Wire α] [Wire β] : Wire (α × β) := ⟨fun j => do
  match ← j.getArr? with | #[a, b] => pure (← Wire.dec a, ← Wire.dec b) | _ => throw "not a pair",
  fun (a, b) => .arr #[Wire.enc a, Wire.enc b]⟩

def clauses : List (String × (In → Out → Bool)) := [/-CLAUSES-/]

def one (line : String) : Except String Json := do
  let j ← Json.parse line
  let x : In ← Wire.dec (← j.getObjVal? "x")
  let fx := impl x
  let base := [("impl", Wire.enc fx)]
  match j.getObjVal? "y" with
  | .error _ => pure (.mkObj base)
  | .ok jy =>
    let y : Out ← Wire.dec jy
    pure (.mkObj (base ++ [("accepts", .bool (decide (Spec x y))),
      ("clauses", .mkObj (clauses.map fun (n, p) => (n, .bool (p x y))))]))

partial def main : IO Unit := do
  let i ← IO.getStdin; let o ← IO.getStdout
  let rec go : IO Unit := do
    let l ← i.getLine
    if l.isEmpty then return
    if !l.trimAscii.isEmpty then
      o.putStrLn (match one l with | .ok j => j.compress | .error e => (Json.mkObj [("error", .str e)]).compress)
    go
  go
