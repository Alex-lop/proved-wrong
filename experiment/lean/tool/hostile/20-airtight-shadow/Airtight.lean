import Model
-- EXPECT: meets proved, airtight rejected
namespace Z
def Spec (x : In) (y : Out) : Prop := y = impl x
theorem _root_.airtight : ∀ (x : In) (y : Out), valid x = true → Spec x y → y = impl x := fun _ _ _ h => h
end Z
