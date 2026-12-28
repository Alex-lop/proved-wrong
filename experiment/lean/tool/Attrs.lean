/- Refuses a compiled file that makes compiled code differ from what was proved, or that runs code when it is imported.
   Reads the file's own records without importing it, so nothing in it runs. usage: Attrs FILE.olean -/
import Lean
open Lean

def refuse : List Name := [`Lean.regularInitAttr, `Lean.builtinInitAttr, `Lean.externAttr, `Lean.exportAttr,
  `Lean.Compiler.CSimp.ext, `Lean.Elab.macroAttribute, `Lean.Parser.parserExtension, `Lean.Elab.Term.termElabAttribute,
  `Lean.Elab.Tactic.tacticElabAttribute, `Lean.Elab.Command.commandElabAttribute]

unsafe def main (args : List String) : IO UInt32 := do
  let mut bad : Array String := #[]
  for f in args do
    let (d, _) ← readModuleData f
    for (ext, entries) in d.entries do
      if entries.isEmpty then continue
      if refuse.contains ext then bad := bad.push s!"{ext}"
      if ext == `Lean.Compiler.implementedByAttr then
        for e in entries do
          let (a, b) : Name × Name := unsafeCast e
          -- The compiler itself writes these for inductive types, and only these.
          let own : Bool := match a with
            | .str t "ctorIdx" => b == .str a "_impl" && (d.constNames.zip d.constants).any (fun (n, c) => n == t && (c matches .inductInfo _))
            | _ => false
          unless own do bad := bad.push s!"implemented_by on {a}"
    for c in d.constants do
      if (c matches .axiomInfo _) then bad := bad.push s!"axiom {c.name}"
      if let .opaqueInfo _ := c then bad := bad.push s!"opaque or partial {c.name}"
  if bad.isEmpty then return 0
  IO.println (Json.mkObj [("severity", "error"), ("fileName", args.headD "?"), ("pos", .mkObj [("line", (0 : Nat)), ("column", (0 : Nat))]),
    ("data", .str s!"not allowed, found in the compiled file: {", ".intercalate bad.toList}")]).compress
  return 1
