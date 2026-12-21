/- Reconstructed request template. Each requested result is only a
   proposition definition here. No proofs from the answer are imported. -/
import CollisionRing
import Front
noncomputable section
namespace WindowBridge
open CollisionRing
open scoped RealInnerProductSpace
def lastX (b : V) : ℝ := b 0/2

def scalar_checks : Prop :=
  ∀ {b : V} (_h : onCircle b),
  2*((b 0)^2+(b 1)^2+(b 2)^2)=9*b 0 ∧
    2*b 0+2*b 1+b 2=9

def side_from_x : Prop :=
  ∀ {b : V} (_h : onCircle b),
  dist b blueOut ^ 2 = 9*(lastX b-1)

def smooth_iff_one : Prop :=
  ∀ {b : V} (_h : onCircle b),
  normalOnly N b ↔ lastX b=1

def same_depth : Prop :=
  ∀ {b : V} (_h : onCircle b) (_z : b 2=1),
  lastX b=1 ∨ lastX b=17/8

def discarded_distance : Prop :=
  dist other blueOut ^ 2=81/8
end WindowBridge
