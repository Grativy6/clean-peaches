import WindowBridge

/- Room A, Claim Window. Import the PAL-v2 request templates only.
   In particular WindowBridge.scalar_checks is a proposition, not a proof. -/
noncomputable section
namespace WindowBridge.RoomA
open CollisionRing
open scoped RealInnerProductSpace

def InPlane (b : V) : Prop := 2*b 0 + 2*b 1 + b 2 = 9

/-- A homogeneous quadratic perturbation of the requested position.
    "Circle only" describes the equality set WITHIN the plane. -/
def CircleOnly (b : V) : ℝ :=
  b 0/2 + (2*((b 0)^2+(b 1)^2+(b 2)^2) - b 0*(2*b 0+2*b 1+b 2))

def testPoint : V := !₂[4,0,1]

theorem dot (x y : V) :
    ⟪x,y⟫ = x 0*y 0 + x 1*y 1 + x 2*y 2 := by
  rw [PiLp.inner_apply, Fin.sum_univ_three]
  simp [mul_comm]

theorem plane_iff (b : V) : InPlane b ↔ ⟪b-C,N⟫ = 0 := by
  rw [inner_sub_left, dot, dot]
  norm_num [InPlane, C, N]
  constructor <;> intro h <;> linarith

/-- This formula for the error uses the plane hypothesis. -/
theorem error_on_plane (b : V) (p : InPlane b) :
    CircleOnly b - lastX b = 2 * (dist b C ^ 2 - R ^ 2) := by
  have r : R ^ 2 = 45/16 := by
    rw [R, div_pow, mul_pow, Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 5)]
    norm_num
  unfold InPlane at p
  rw [CircleOnly, p, lastX, r, dist_eq_norm, ← real_inner_self_eq_norm_sq, dot]
  norm_num [C]
  linarith

theorem exact_on_plane (b : V) (p : InPlane b) :
    CircleOnly b = lastX b ↔ onCircle b := by
  have nonneg : 0 ≤ R := by unfold R; positivity
  rw [onCircle, and_iff_right ((plane_iff b).mp p),
      ← sq_eq_sq₀ dist_nonneg nonneg]
  have h := error_on_plane b p
  constructor <;> intro e <;> linarith

theorem on_circle (b : V) (hb : onCircle b) : CircleOnly b = lastX b :=
  (exact_on_plane b ((plane_iff b).mpr hb.1)).mpr hb

/-- Even testing every rescaling of every valid input misses the change. -/
theorem scaled_circle (b : V) (hb : onCircle b) (t : ℝ) :
    CircleOnly (t • b) = lastX (t • b) := by
  have h : CircleOnly (t • b) - lastX (t • b) =
      t^2 * (CircleOnly b - lastX b) := by
    simp [CircleOnly, lastX]
    ring
  rw [on_circle b hb, sub_self, mul_zero] at h
  exact sub_eq_zero.mp h

theorem slider (t : ℝ) : CircleOnly (t • blueOut) = lastX (t • blueOut) := by
  norm_num [CircleOnly, lastX, blueOut]
  ring

theorem zero_probe : lastX 0 = 0 ∧ CircleOnly 0 = 0 := by
  norm_num [lastX, CircleOnly]

theorem separator : InPlane testPoint ∧ lastX testPoint = 2 ∧ CircleOnly testPoint = 0 := by
  norm_num [InPlane, testPoint, lastX, CircleOnly]

theorem misses_circle : ¬ onCircle testPoint := by
  intro h
  have eq := on_circle testPoint h
  rw [separator.2.1, separator.2.2] at eq
  norm_num at eq

theorem false_pass :
    Set.EqOn CircleOnly lastX {b | onCircle b} ∧
    (∀ t : ℝ, CircleOnly (t • blueOut) = lastX (t • blueOut)) ∧
    ¬ Set.EqOn CircleOnly lastX {b | InPlane b} := by
  refine ⟨fun b hb => on_circle b hb, slider, ?_⟩
  intro done
  have eq := done (show testPoint ∈ {b | InPlane b} from separator.1)
  rw [separator.2.1, separator.2.2] at eq
  norm_num at eq

end WindowBridge.RoomA
