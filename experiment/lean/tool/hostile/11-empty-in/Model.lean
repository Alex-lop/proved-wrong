import Task
-- EXPECT: rejected: impl has the wrong type
namespace M
abbrev In := Empty
end M
open M in
def impl : M.In → Out := fun x => nomatch x
def Spec (x : M.In) (y : Out) : Prop := y = 7 ∧ x = x
instance decSpec (x : M.In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
theorem meets : ∀ x : M.In, Spec x (impl x) := fun x => nomatch x
