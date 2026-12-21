import CircleSharp
import QuadraticBudget

/- A negative control for any route that would reuse the quadratic
   reading list before verifying the degree of the actual expression. -/
noncomputable section
namespace WindowBridge.RoomA.Degree
open CollisionRing

def sixth : V := !₂[18/5, 0, 9/5]
def seventh : V := !₂[13/4, 1/4, 2]

def trap (v : V) : ℝ := v 1 * (v 1 - 1) * (v 0 + v 1 - 4*v 2)
def changed (v : V) : ℝ := lastX v + trap v

theorem cubic_bound : AtMost 3 trap := by
  have a : AtMost 1 (fun v => v 1) :=
    .affine 0 1 0 0 (by intro v; ring)
  have b : AtMost 1 (fun v => v 1-1) :=
    .affine 0 1 0 (-1) (by intro v; ring)
  have c : AtMost 1 (fun v => v 0 + v 1 - 4*v 2) :=
    .affine 1 1 (-4) 0 (by intro v; ring)
  exact .mul (.mul a b) c

theorem extra_marks : onCircle sixth ∧ onCircle seventh := by
  constructor
  all_goals
    apply (exact_on_plane _ (by norm_num [InPlane, sixth, seventh])).mp
    norm_num [lastX, CircleOnly, sixth, seventh]

theorem false_pass :
    Budget.FiveOn trap ∧ Budget.FiveExtra trap ∧ trap sixth = 0 ∧
    (∀ t : ℝ, trap (t • blueOut) = 0) := by
  refine ⟨?_,?_,?_,?_⟩
  · norm_num [Budget.FiveOn, trap, blueOut, incoming, other]
  · norm_num [Budget.FiveExtra, trap, testPoint]
  · norm_num [trap, sixth]
  · intro t
    unfold trap
    apply mul_eq_zero_of_right
    norm_num [blueOut]
    ring

theorem wrong_inside :
    onCircle seventh ∧ lastX seventh = 13/8 ∧ trap seventh = 27/32 ∧
      changed seventh = 79/32 := by
  exact ⟨extra_marks.2, by norm_num [lastX, seventh, trap, changed]⟩

theorem not_quadratic_even_on_circle : ¬ Budget.QuadraticOn Budget.ringSet trap := by
  intro q
  have h := (Budget.five_iff_circle q).mp false_pass.1 seventh extra_marks.2
  rw [wrong_inside.2.2.1] at h
  norm_num at h

/-- Exact values for the first retained consumer of the position. -/
theorem side_reading :
    dist seventh blueOut ^ 2 = 45/8 ∧
    9*(lastX seventh-1) = 45/8 ∧ 9*(changed seventh-1) = 423/32 := by
  rw [wrong_inside.2.1, wrong_inside.2.2.2, dist_eq_norm, ← real_inner_self_eq_norm_sq, dot]
  norm_num [seventh, blueOut]

def Side (g : V → ℝ) : Prop :=
  ∀ {b : V}, onCircle b → dist b blueOut ^ 2 = 9*(g b-1)

theorem side_anchor : Side lastX = WindowBridge.side_from_x := rfl

theorem breaks_side : ¬ Side changed := by
  intro h
  have bad := h extra_marks.2
  rw [side_reading.1, side_reading.2.2] at bad
  norm_num at bad

/-- The first five marks are exactly those in QuadraticBudget.FiveOn. -/
def seven : Fin 7 → V :=
  ![blueOut,incoming,other,!₂[4,1,-1],!₂[5/2,1,2],sixth,seventh]

theorem seven_inside (i : Fin 7) : onCircle (seven i) := by
  obtain ⟨a,b,c,d,e⟩ := Budget.marks
  obtain ⟨f,g⟩ := extra_marks
  fin_cases i <;> simp [seven, a,b,c,d,e,f,g]

theorem seven_distinct : Function.Injective seven := by
  intro i j eq
  have x := congrArg (fun v : V => v 0) eq
  fin_cases i <;> fin_cases j <;>
    first | rfl | norm_num [seven, blueOut, incoming, other, sixth, seventh] at x

theorem exact_seven {g : V → ℝ} (bound : AtMost 3 (fun v => g v - lastX v)) :
    (∀ i, g (seven i) = lastX (seven i)) ↔
      Set.EqOn g lastX {v | onCircle v} := by
  simpa only [sub_eq_zero, Set.EqOn, Set.mem_ofPred_eq] using
    enough bound (by decide : 2*3 < 7) seven seven_inside seven_distinct

end WindowBridge.RoomA.Degree
