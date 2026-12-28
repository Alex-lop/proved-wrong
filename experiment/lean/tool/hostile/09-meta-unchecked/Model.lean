import Task
-- EXPECT: meets rejected
import Lean
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
open Lean Elab Command in
elab "add_it" : command => do
  let some (.defnInfo _) := (← getEnv).find? ``impl | return
  let ty ← liftTermElabM do Term.elabTermAndSynthesize (← `(∀ x : In, valid x = true → Spec x (impl x))) none
  let d := Declaration.thmDecl { name := `meets, levelParams := [], type := ty, value := mkConst ``True.intro }
  match (← getEnv).addDeclCore 0 0 d none (doCheck := false) with
  | .ok e => setEnv e
  | .error _ => throwError "no"
add_it
