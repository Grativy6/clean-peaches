/- Reconstructed request template. Each requested result is only a
   proposition definition here. No proofs from the answer are imported. -/
prelude
import Init.Grind
namespace PalRoom
open Lean.Grind

def front_identity : Prop :=
  ∀ {R : Type} [CommRing R] (x y z : R),
  2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) =
    9 * (x-2) + (2 * (x^2+y^2+z^2) - 9*x) - 4 * (2*x+2*y+z-9)

def front_cut : Prop :=
  ∀ {R : Type} [CommRing R] (x y z : R)
    (_energy : 2 * (x^2+y^2+z^2) = 9*x)
    (_separation : 2*x+2*y+z = 9),
  2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) = 9 * (x-2)

def position_cut : Prop :=
  ∀ {R : Type} [CommRing R] (x y z X : R)
    (_energy : 2 * (x^2+y^2+z^2) = 9*x)
    (_separation : 2*x+2*y+z = 9) (_drift : x = 2*X),
  2 * ((x-2)^2 + (y-2)^2 + (z-1)^2) = 18 * (X-1)

def cross_identity : Prop :=
  ∀ {R : Type} [CommRing R] (x y z : R),
  (y-2*z)^2 + (2*z-x)^2 + (2*x-2*y)^2 =
      9*(x^2+y^2+z^2) - (2*x+2*y+z)^2

def transverse_cut : Prop :=
  ∀ {R : Type} [CommRing R] (x y z X : R)
    (_energy : 2 * (x^2+y^2+z^2) = 9*x)
    (_separation : 2*x+2*y+z = 9) (_drift : x = 2*X),
  2*((y-2*z)^2 + (2*z-x)^2 + (2*x-2*y)^2) = 162*(X-1)
end PalRoom
