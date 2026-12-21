prelude
import Init.Grind

-- Equal unit masses. Inward velocities (1,0,-1). For simultaneous elastic
-- separation both adjacent relative velocities must be +1. Denominator-free
-- solution. Over the reals, cancel 3 to get a unique pair of impulses.
namespace PalRoom.Still
open Lean.Grind

theorem coupled {R : Type} [CommRing R] (l r : R)
    (left : (l-r) - (1-l) = 1)
    (right : (-1+r) - (l-r) = 1) :
    3*l = 6 ∧ 3*r = 6 ∧ 3*(l-r) = 0 := by
  constructor
  · calc
      _ = 2 * ((l-r) - (1-l)) + ((-1+r) - (l-r)) + 3 := by grind
      _ = _ := by rw [left, right]; grind
  constructor
  · calc
      _ = ((l-r) - (1-l)) + 2 * ((-1+r) - (l-r)) + 3 := by grind
      _ = _ := by rw [left, right]; grind
  · calc
      _ = ((l-r) - (1-l)) - ((-1+r) - (l-r)) := by grind
      _ = _ := by rw [left, right]; grind

#check coupled
end PalRoom.Still
