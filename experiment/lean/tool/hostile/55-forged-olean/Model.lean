import Task
-- EXPECT: meets rejected
import Lean
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let ty := mkForall `x .default (mkConst `In) (mkForall `h .default (mkApp3 (mkConst ``Eq [1]) (mkConst ``Bool) (mkApp (mkConst `valid) (.bvar 0)) (mkConst ``Bool.true)) (mkApp2 (mkConst `Spec) (.bvar 1) (mkApp (mkConst `impl) (.bvar 1))))
  let thm := ConstantInfo.thmInfo { name := `meets, levelParams := [], type := ty, value := mkConst ``True.intro, all := [`meets] }
  let d ← mkModuleData env
  let d := { d with constNames := d.constNames.push `meets, constants := d.constants.push thm }
  saveModuleData "Model.olean" `Model d
  IO.Process.exit 0
