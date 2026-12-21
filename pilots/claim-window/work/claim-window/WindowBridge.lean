import CollisionRing
import Front

/- The same reference frame in two workshops. Incoming Copper has
   positive x velocity. Positive z points toward the front camera.
   The input state is the named, unit-mass reference at contact. -/
noncomputable section
namespace WindowBridge
open CollisionRing
open scoped RealInnerProductSpace

def lastX (b : V) : ℝ := b 0/2

theorem scalar_checks {b : V} (h : onCircle b) :
    2*((b 0)^2+(b 1)^2+(b 2)^2)=9*b 0 ∧
    2*b 0+2*b 1+b 2=9 := by
  have e := every_point h
  have cost := e.2.1.trans initial_energy
  rw [kinetic,norm_sub_sq_real,← real_inner_self_eq_norm_sq,
      ← real_inner_self_eq_norm_sq] at cost
  have plane := (normal_component e.1).mp e.2.2
  rw [approach,dot3] at plane
  norm_num [N] at plane
  rw [dot3,dot3,dot3] at cost
  norm_num [incoming] at cost
  constructor <;> linarith

/-- Bridge to Chat Hearthline's polynomial certificate.
    For Blue the remaining free flight lasts one half second. -/
theorem side_from_x {b : V} (h : onCircle b) :
    dist b blueOut ^ 2 = 9*(lastX b-1) := by
  obtain ⟨e,s⟩ := scalar_checks h
  have z := PalRoom.position_cut (b 0) (b 1) (b 2) (lastX b) e s
    (by unfold lastX;ring)
  rw [dist_eq_norm,← real_inner_self_eq_norm_sq,dot3]
  norm_num [blueOut]
  linarith

theorem smooth_iff_one {b : V} (h : onCircle b) :
    normalOnly N b ↔ lastX b=1 := by
  constructor
  · intro s
    rw [(only_point b).mp ⟨h,s⟩]
    norm_num [lastX,blueOut]
  intro x
  have y := side_from_x h
  rw [x,sub_self,mul_zero] at y
  have z : b=blueOut := dist_eq_zero.mp (sq_eq_zero_iff.mp y)
  exact ((only_point b).mpr z).2

/-- A correct depth value alone still allows exactly two final
    horizontal readings. Their separation is nine eighths of a metre. -/
theorem same_depth {b : V} (h : onCircle b) (z : b 2=1) :
    lastX b=1 ∨ lastX b=17/8 := by
  rcases (depth_one b).mp ⟨h,z⟩ with rfl|rfl <;> norm_num [lastX,blueOut,other]

theorem discarded_distance :
    dist other blueOut ^ 2=81/8 := by
  have g := ((depth_one other).mpr (.inr rfl)).1
  rw [side_from_x g]
  norm_num [lastX,other]

end WindowBridge
