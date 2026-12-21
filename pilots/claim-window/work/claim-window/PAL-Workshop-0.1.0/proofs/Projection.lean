prelude
import Init.Grind

-- PAL Room 00 / Beyond the reference. Equality of outgoing kinetic energies
-- for two candidates with equal total momentum and equal normal separation.
namespace PalRoom.General
open Lean.Grind

variable {R : Type} [CommRing R]

def sq (x y z : R) : R := x^2 + y^2 + z^2
def dot (a b c x y z : R) : R := a*x + b*y + c*z

-- a,b,c and u,v,w are the two smooth outputs. k = mB/mA.
-- x,y,z is an alternative change to B. Momentum forces -k times it on A.
-- t recovers the incoming relative velocity along the normal (i,j,l).
-- Keeping the factor k avoids any division in the algebraic proof.
theorem projection (a b c u v w x y z i j l k t : R)
    (energy : sq (a-k*x) (b-k*y) (c-k*z) + k*sq (u+x) (v+y) (w+z)
          = sq a b c + k*sq u v w)
    (tangent : dot i j l x y z = 0) :
    k*((1+k)*sq x y z) = 2*k*dot (a-u+t*i) (b-v+t*j) (c-w+t*l) x y z := by
  calc
    _ = 2*k*dot (a-u+t*i) (b-v+t*j) (c-w+t*l) x y z +
        ((sq (a-k*x) (b-k*y) (c-k*z) + k*sq (u+x) (v+y) (w+z)) -
          (sq a b c + k*sq u v w)) - 2*k*t*dot i j l x y z := by
        simp only [sq, dot]
        grind
    _ = _ := by rw [energy, tangent]; grind

#check projection
end PalRoom.General
