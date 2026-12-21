prelude
import Init.Grind

-- PAL Room 00 / What does one front coordinate buy?
-- Coordinates are numerical SI values. z is measured in the oriented depth
-- direction of the selected world (replace physical z by -z for the mirror).
namespace PalRoom
open Lean.Grind

theorem front_identity {R : Type} [CommRing R] (x y z : R) :
    2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) =
    9 * (x-2) + (2 * (x^2+y^2+z^2) - 9*x) - 4 * (2*x+2*y+z-9) := by
  grind

theorem front_cut {R : Type} [CommRing R] (x y z : R)
    (energy : 2 * (x^2+y^2+z^2) = 9*x)
    (separation : 2*x+2*y+z = 9) :
    2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) = 9 * (x-2) := by
  rw [front_identity, energy, separation]
  grind

-- X is Blue's final x in metres. The use of 2 here avoids requiring
-- division, an order, or characteristic zero in the algebraic certificate.
theorem position_cut {R : Type} [CommRing R] (x y z X : R)
    (energy : 2 * (x^2+y^2+z^2) = 9*x)
    (separation : 2*x+2*y+z = 9) (drift : x = 2*X) :
    2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) = 18 * (X-1) := by
  rw [front_cut x y z energy separation, drift]
  grind

-- Cross against the unnormalised (2,2,1). This is three times the
-- tangential impulse in norm for the one kilogram reference body.
theorem cross_identity {R : Type} [CommRing R] (x y z : R) :
    (y-2*z)^2 + (2*z-x)^2 + (2*x-2*y)^2 =
      9*(x^2+y^2+z^2) - (2*x+2*y+z)^2 := by
  grind

theorem transverse_cut {R : Type} [CommRing R] (x y z X : R)
    (energy : 2 * (x^2+y^2+z^2) = 9*x)
    (separation : 2*x+2*y+z = 9) (drift : x = 2*X) :
    2*((y-2*z)^2 + (2*z-x)^2 + (2*x-2*y)^2) = 162*(X-1) := by
  rw [cross_identity, separation]
  calc
    _ = 9 * (2*(x^2+y^2+z^2)) - 162 := by grind
    _ = _ := by rw [energy, drift]; grind

#check front_identity
#check front_cut
#check position_cut
#check cross_identity
#check transverse_cut
end PalRoom
