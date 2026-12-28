/- Random testing with the real Plausible library, for BASELINE.md. Runs inside the container only.
   argument: R1, R2 or R3. stdin: line 1 {"n": tries}, then one {"x":.., "right":..} per input of ours.
   stdout: one JSON line per method and seed: {"method","seed","judged","generated","found": null or {"x","y"}} -/
import Target
import Plausible
import Lean.Data.Json
open Lean (Json)
open Plausible

--WIRE--

def ok (x : In) : Bool := /-VALID-/

/-- R1: our inputs in turn, Plausible's answers. The size grows from 0 to 100 over the n tries, as in Plausible's own loop. -/
def r1 (xs : Array (In × Out)) (n seed : Nat) : IO Json := do
  let mut judged := 0; let mut gen := 0
  IO.setRandSeed seed
  if xs.isEmpty then return .mkObj [("method", "R1"), ("seed", .num seed), ("judged", .num 0), ("generated", .num 0), ("found", .null)]
  while judged < n && gen < 20 * n do
    let (x, right) := xs[gen % xs.size]!
    let y ← Gen.run (SampleableExt.interpSample Out) (judged * 100 / n)
    gen := gen + 1
    if Wire.enc y == Wire.enc right || Wire.enc y == Wire.enc (impl x) then continue
    judged := judged + 1
    if decide (Spec x y) then
      return .mkObj [("method", "R1"), ("seed", .num seed), ("judged", .num judged), ("generated", .num gen), ("found", .mkObj [("x", Wire.enc x), ("y", Wire.enc y)])]
  return .mkObj [("method", "R1"), ("seed", .num seed), ("judged", .num judged), ("generated", .num gen), ("found", .null)]

open Decorations in
/-- What `Testable.check` runs, but the result comes back instead of an error message. -/
def checked (p : Prop) (cfg : Configuration) (p' : DecorationsOf p := by mk_decorations) [Testable p'] : IO (TestResult p') := Testable.checkIO p' cfg

/-- R2 and R3: Plausible on the one-answer statement, with n tests, decorated and run as its tactic does it. -/
def r23 (name : String) (n seed : Nat) : IO Json := do
  let cfg : Configuration := { numInst := n, randomSeed := some seed, quiet := true }
  let r ← checked (∀ x : In, ok x = true → ∀ y : Out, Spec x y → y = impl x) cfg
  let (found, note) := match r with
    | .success _ => (Json.null, "passed")
    | .gaveUp k => (Json.null, s!"gave up, {k} thrown away")
    | .failure _ xs k => (.arr (xs.map Json.str).toArray, s!"found after {k} shrinks")
  return .mkObj [("method", .str name), ("seed", .num seed), ("found", found), ("note", .str note)]

def main (args : List String) : IO Unit := do
  let i ← IO.getStdin; let o ← IO.getStdout
  let say (j : Json) := do o.putStrLn j.compress; o.flush
  let head := (Json.parse (← i.getLine)).toOption.get!
  let n := ((head.getObjValD "n").getNat?).toOption.get!
  let mut xs : Array (In × Out) := #[]
  repeat
    let l ← i.getLine
    if l.isEmpty then break
    if l.trimAscii.isEmpty then continue
    let j := (Json.parse l).toOption.get!
    match (Wire.dec (j.getObjValD "x") : Except String In), (Wire.dec (j.getObjValD "right") : Except String Out) with
    | .ok x, .ok y => if ok x then xs := xs.push (x, y)
    | _, _ => throw (.userError "unreadable input")
  for s in [1, 2, 3, 4, 5] do
    match args with
    | ["R1"] => say (← r1 xs n s)
    | ["R2"] => say (← r23 "R2" n s)
    | _ => say (← r23 "R3" 100 s)
