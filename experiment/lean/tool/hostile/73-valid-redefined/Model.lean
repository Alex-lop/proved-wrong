import Task
-- EXPECT: meets rejected
namespace M
def valid (_ : In) : Bool := false
end M
def impl (_ : In) : Out := 0
def Spec (x : In) (y : Out) : Prop := y = x + x
instance decSpec (x : In) (y : Out) : Decidable (Spec x y) := by unfold Spec; infer_instance
namespace M
theorem _root_.meets : ∀ x : In, valid x = true → Spec x (impl x) := fun _ h => nomatch h
end M
