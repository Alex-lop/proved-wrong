/- Trusted. Reads the solution as a text export (never a compiled file) and prints facts about it as JSON:
   axioms behind each theorem, the clauses of Spec, and what Spec shares with impl. -/
import Lean
import LeanExport.Parse
open Lean

abbrev Consts := Std.HashMap Name ConstantInfo

partial def reach (m : Consts) (todo : List Name) (seen : NameSet := {}) : NameSet :=
  match todo with
  | [] => seen
  | n :: rest =>
    if seen.contains n then reach m rest seen else
    match m[n]? with
    | none => reach m rest (seen.insert n)
    | some ci =>
      let more := ci.getUsedConstantsAsSet.toList ++ (match ci with
        | .inductInfo i => i.ctors | .ctorInfo c => [c.induct] | .recInfo r => r.all | _ => [])
      reach m (more ++ rest) (seen.insert n)

partial def conj (e : Expr) : List Expr :=
  match e.consumeMData.and? with | some (a, b) => conj a ++ conj b | none => [e.consumeMData]

/-- `y = f x` or `f x = y`, where the other side does not mention `y` (bvar 0). -/
def isEquation (e : Expr) : Bool :=
  match e.eq? with
  | some (_, a, b) => (a == .bvar 0 && !b.hasLooseBVar 0) || (b == .bvar 0 && !a.hasLooseBVar 0)
  | none => false

/-- What `leanexport` does to every expression (LeanExport.removeMData), done to our own copy before comparing. -/
partial def norm (e : Expr) : StateM (Std.HashMap Expr Expr) Expr := do
  if let some x := (← get)[e]? then return x
  let e' ← match e with
    | .mdata _ b => norm b
    | .app f a => pure <| e.updateApp! (← norm f) (← norm a)
    | .lam _ d b _ => pure <| e.updateLambdaE! (← norm d) (← norm b)
    | .forallE _ d b _ => pure <| e.updateForallE! (← norm d) (← norm b)
    | .letE _ d v b _ => pure <| e.updateLet! (← norm d) (← norm v) (← norm b) false
    | .proj _ _ b => pure <| e.updateProj! (← norm b)
    | _ => pure e
  modify (·.insert e e')
  pure e'
def clean (e : Expr) : Expr := (norm e).run' {}

/-- Same kind, same type, same content. -/
def same (a b : ConstantInfo) : Bool :=
  a.name == b.name && a.levelParams == b.levelParams && clean a.type == clean b.type && match a, b with
  | .thmInfo _, .thmInfo _ | .axiomInfo _, .axiomInfo _ => true
  | .defnInfo x, .defnInfo y => x.safety == y.safety && clean x.value == clean y.value
  | .opaqueInfo x, .opaqueInfo y => x.isUnsafe == y.isUnsafe && clean x.value == clean y.value
  | .quotInfo x, .quotInfo y => x.kind == y.kind
  | .inductInfo x, .inductInfo y => x.ctors == y.ctors && x.numParams == y.numParams && x.numIndices == y.numIndices && x.all == y.all
  | .ctorInfo x, .ctorInfo y => x.induct == y.induct && x.cidx == y.cidx && x.numFields == y.numFields
  | .recInfo x, .recInfo y => x.k == y.k && x.all == y.all && x.rules.length == y.rules.length &&
      (x.rules.zip y.rules).all fun (p, q) => p.ctor == q.ctor && p.nfields == q.nfields && clean p.rhs == clean q.rhs
  | _, _ => false

/-- usage: Facts EXPORT IMPORT,IMPORT.. THEOREM... -/
def main (args : List String) : IO UInt32 := do
  let file :: imports :: thms := args | throw (.userError "usage: Facts EXPORT IMPORTS THEOREM...")
  initSearchPath (← findSysroot)
  let core ← importModules ((imports.splitOn ",").map fun i => { module := i.toName }).toArray {}
  let ex ← LeanExport.parseStream (.ofHandle (← IO.FS.Handle.mk file .read))
  let m := ex.constMap
  -- The comparator does not look inside Spec. So every library name in the export must mean what our library says it means.
  for (n, c) in m do
    if let some mine := core.find? n then
      unless same mine c do
        IO.eprintln s!"error: the file redefines {n} from Lean's own library"
        return 1
  let own (s : NameSet) := s.toList.filter fun n => !core.contains n && n != `In && n != `Out && n != `valid
  let js (l : List Name) := Json.arr (l.map (.str ·.toString)).toArray
  let axiomsOf (n : Name) := (reach m [n]).toList.filter fun a => m[a]? matches some (.axiomInfo _)
  let opaques (s : NameSet) := (own s).filter fun a => m[a]? matches some (.opaqueInfo _)
  let body := (m[`Spec]?.bind (·.value?)).map (·.getLambdaBody)
  let leaves := (body.map conj).getD []
  let clause (e : Expr) : Option Name :=
    if e.getAppArgs == #[.bvar 1, .bvar 0] then e.getAppFn.constName? else none
  let unfold (e : Expr) : Expr := match clause e with
    | some c => ((m[c]?.bind (·.value?)).map (·.getLambdaBody)).getD e | none => e
  -- Which of our own Kit lemmas a proof rests on, so the board can say so.
  let kitOf (n : Name) := (reach m [n]).toList.filter fun a =>
    (core.getModuleIdxFor? a).any fun i => core.header.moduleNames[i.toNat]! == `Kit
  let sSpec := reach m [`Spec]; let sImpl := reach m [`impl]
  let shared := (own sSpec).filter sImpl.contains
  -- A function from In to Out inside Spec means Spec computes an answer, whatever the function is called.
  let val (n : Name) := ((m[n]?.bind (·.value?)).getD (.const n []))
  let plain (e : Expr) := e.replace fun | .const `In _ => some (val `In) | .const `Out _ => some (val `Out) | _ => none
  let computes := (own sSpec).filter fun n => match (m[n]?.map (plain ·.type)) with
    | some (.forallE _ a b _) => a == val `In && b == val `Out | _ => false
  IO.println (Json.mkObj [
    ("axioms", .mkObj (thms.map fun t => (t, js (axiomsOf t.toName)))),
    ("kit", .mkObj (thms.map fun t => (t, js (kitOf t.toName)))),
    ("clauses", .arr (leaves.map fun e => (clause e).elim Json.null (.str ·.toString)).toArray),
    ("spec_uses_impl", .bool (sSpec.contains `impl)),
    ("shared_with_impl", js shared),
    ("equation_clauses", .arr ((leaves.flatMap (conj <| unfold ·)).filter isEquation |>.map fun e => .str (toString e)).toArray),
    ("spec_computes_with", js computes),
    ("opaque_in_spec", js (opaques sSpec)),
    ("opaque_in_impl", js (opaques sImpl))]).compress
  return 0
