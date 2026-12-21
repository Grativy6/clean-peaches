/- Reconstructed request template. Each requested result is only a
   proposition definition here. No proofs from the answer are imported. -/
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Module
noncomputable section
namespace CollisionRing
open scoped RealInnerProductSpace
section General
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
def kinetic (a b : E) : ℝ := (‖a‖^2 + ‖b‖^2) / 2
def passes (U N a b : E) : Prop :=
  a + b = U ∧ kinetic a b = kinetic U 0 ∧ ⟪b - a, N⟫ = -⟪(0 : E) - U, N⟫
def normalOnly (N b : E) : Prop := ∃ j : ℝ, b = j • N
def hit (U N : E) := ⟪U,N⟫ • N
def center (U N : E) := (1/2 : ℝ) • (U + hit U N)
def radius (U N : E) := ‖U - hit U N‖ / 2
def locus (U N b : E) : Prop :=
  ⟪b - center U N, N⟫ = 0 ∧ dist b (center U N) = radius U N
variable {U N a b : E}

def normal_component : Prop :=
  ∀ (_p : a + b = U),
  ⟪b - a,N⟫ = -⟪(0 : E) - U,N⟫ ↔ ⟪b,N⟫ = ⟪U,N⟫

def plane : Prop :=
  ∀ (_unit : ⟪N,N⟫ = 1),
  ⟪b - center U N,N⟫ = 0 ↔ ⟪b,N⟫ = ⟪U,N⟫

def residual : Prop :=
  ∀ (U N b : E),
  dist b (center U N)^2 - radius U N^2 =
    (kinetic (U-b) b - kinetic U 0) + ⟪U-b,hit U N⟫

def radius_iff : Prop :=
  ∀ (_p : ⟪b,N⟫ = ⟪U,N⟫),
  dist b (center U N) = radius U N ↔ kinetic (U-b) b = kinetic U 0

def exact_locus : Prop :=
  ∀ (_unit : ⟪N,N⟫ = 1),
  passes U N a b ↔ a = U-b ∧ locus U N b

def swap : Prop :=
  ∀ (U N : E),
  passes U N 0 U

def real_hit : Prop :=
  ∀ (_unit : ⟪N,N⟫=1) (U : E),
  passes U N (U-hit U N) (hit U N)

def impulse_forced : Prop :=
  ∀ (_unit : ⟪N,N⟫=1) (_ok : passes U N a b)
    {j : ℝ} (_line : b=j • N),
  j=⟪U,N⟫

def frictionless_iff : Prop :=
  ∀ (_unit : ⟪N,N⟫=1),
  passes U N a b ∧ normalOnly N b ↔ a=U-hit U N ∧ b=hit U N

def excess : Prop :=
  ∀ (_unit : ⟪N,N⟫=1) (_ok : passes U N a b),
  ‖b‖^2 = ⟪U,N⟫^2 + dist b (hit U N)^2

def shortest : Prop :=
  ∀ (_unit : ⟪N,N⟫=1) (_ok : passes U N a b),
  ‖hit U N‖ ≤ ‖b‖ ∧ (‖hit U N‖ = ‖b‖ ↔ normalOnly N b)
end General
abbrev V := EuclideanSpace ℝ (Fin 3)
def copperAt : V := !₂[-1,-1,-1/2]
def blueAt : V := 0
def N : V := !₂[2/3,2/3,1/3]
def incoming : V := !₂[9/2,0,0]
def copperOut : V := !₂[5/2,-2,-1]
def blueOut : V := !₂[2,2,1]
def C : V := !₂[13/4,1,1/2]
def R : ℝ := 3*Real.sqrt 5/4
def onCircle (b : V) := ⟪b-C,N⟫=0 ∧ dist b C=R

def dot3 : Prop :=
  ∀ (x y : V),
  ⟪x,y⟫ = x 0*y 0 + x 1*y 1 + x 2*y 2

def unit_normal : Prop :=
  ⟪N,N⟫=1

def contact : Prop :=
  blueAt - copperAt = (3/2:ℝ) • N ∧ ‖N‖=1

def approach : Prop :=
  ⟪incoming,N⟫=3

def initial_energy : Prop :=
  kinetic incoming 0 = 81/8

def blue_kick : Prop :=
  hit incoming N=blueOut

def copper_reaction : Prop :=
  incoming-blueOut=copperOut

def center_value : Prop :=
  center incoming N=C

def Rpos : Prop :=
  0<R

def R_sq : Prop :=
  R^2=45/16

def radius_value : Prop :=
  radius incoming N=R

def checks_iff : Prop :=
  ∀ (a b : V),
  passes incoming N a b ↔ a=incoming-b ∧ onCircle b

def every_point : Prop :=
  ∀ {b : V} (_p : onCircle b),
  passes incoming N (incoming-b) b

def only_point : Prop :=
  ∀ (b : V),
  onCircle b ∧ normalOnly N b ↔ b=blueOut

def exactly_one : Prop :=
  ∃! b, onCircle b ∧ normalOnly N b

def exactly_one_pair : Prop :=
  ∀ (a b : V),
  passes incoming N a b ∧ normalOnly N b ↔ a=copperOut ∧ b=blueOut

def kick_size : Prop :=
  ∀ {b : V} (_p : onCircle b) {j : ℝ} (_line : b=j • N),
  j=3

def price : Prop :=
  ∀ {b : V} (_p : onCircle b),
  ‖b‖^2=9+dist b blueOut^2
def point (s t : ℝ) : V :=
  !₂[(13-5*s)/4, 1+s-3*t/4, 1/2+s/2+3*t/2]

def in_plane : Prop :=
  ∀ (s t : ℝ),
  ⟪point s t-C,N⟫=0

def radial : Prop :=
  ∀ (s t : ℝ),
  dist (point s t) C ^ 2 = 45/16 * (s^2+t^2)

def parameter_test : Prop :=
  ∀ (s t : ℝ),
  onCircle (point s t) ↔ s^2+t^2=1

def parameter_checks : Prop :=
  ∀ {s t : ℝ} (_u : s^2+t^2=1),
  passes incoming N (incoming-point s t) (point s t)
def firstCoordinate (b : V) := (13-4*b 0)/5
def secondCoordinate (b : V) := (2*b 2-1-firstCoordinate b)/3

def undo : Prop :=
  ∀ (s t : ℝ),
  firstCoordinate (point s t)=s ∧ secondCoordinate (point s t)=t

def reconstruct : Prop :=
  ∀ {b : V} (_p : ⟪b-C,N⟫=0),
  point (firstCoordinate b) (secondCoordinate b)=b

def parameterize : Prop :=
  ∀ (b : V),
  onCircle b ↔ ∃! p : ℝ × ℝ, p.1^2+p.2^2=1 ∧ point p.1 p.2=b

def frictionless_parameter : Prop :=
  ∀ (s t : ℝ),
  onCircle (point s t) ∧ normalOnly N (point s t) ↔ s=1 ∧ t=0

def antipodes : Prop :=
  passes incoming N 0 incoming ∧ ¬normalOnly N incoming ∧
    incoming-C = -(blueOut-C)

def wrong_way : Prop :=
  passes incoming N (!₂[5/4,-7/4,1]) (!₂[13/4,7/4,-1]) ∧
    ¬normalOnly N (!₂[13/4,7/4,-1])
def other : V := !₂[17/4,-1/4,1]

def different : Prop :=
  other ≠ blueOut

def depth_one : Prop :=
  ∀ (b : V),
  onCircle b ∧ b 2=1 ↔ b=blueOut ∨ b=other

def depth_alone_fails : Prop :=
  ¬∃ read : ℝ → Prop, ∀ b : V, onCircle b → (read (b 2) ↔ normalOnly N b)

def depth_with_up : Prop :=
  ∀ (b : V),
  onCircle b ∧ b 2=1 ∧ 0<b 1 ↔ b=blueOut
end CollisionRing
