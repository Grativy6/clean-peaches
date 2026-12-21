import Meaning
import Repair

/- The five request templates declare propositions. No proof from a
   submitted answer is used. Here we isolate the actual uses of lastX
   and prove their exact power as tests of an arbitrary replacement. -/
noncomputable section
namespace WindowBridge.RoomB
open CollisionRing ClaimWindow.Handoff
open scoped RealInnerProductSpace

def circle : Set V := {b | onCircle b}
def plane : Set V := {b | 2*b 0+2*b 1+b 2=9}

def side (g : V → ℝ) : Prop :=
  ∀ {b : V} (_h : onCircle b), dist b blueOut ^ 2 = 9*(g b-1)

def smooth (g : V → ℝ) : Prop :=
  ∀ {b : V} (_h : onCircle b), normalOnly N b ↔ g b=1

def depth (g : V → ℝ) : Prop :=
  ∀ {b : V} (_h : onCircle b) (_z : b 2=1), g b=1 ∨ g b=17/8

def uses (g : V → ℝ) := side g ∧ smooth g ∧ depth g

theorem anchors : side lastX = side_from_x ∧ smooth lastX = smooth_iff_one ∧
    depth lastX = same_depth := ⟨rfl, rfl, rfl⟩

theorem inner3 (x y : V) :
    ⟪x,y⟫ = x 0*y 0 + x 1*y 1 + x 2*y 2 := by
  rw [PiLp.inner_apply, Fin.sum_univ_three]
  simp [mul_comm]

theorem on_plane {b : V} (h : onCircle b) : 2*b 0+2*b 1+b 2=9 :=
  (Meaning.on_plane_iff b).mp (Meaning.on_circle b h)

theorem norm3 (x y : V) :
    dist x y ^ 2 = (x 0-y 0)^2+(x 1-y 1)^2+(x 2-y 2)^2 := by
  rw [dist_eq_norm, ← real_inner_self_eq_norm_sq, inner3]
  simp [sq]

theorem coordinate_cost {b : V} (h : onCircle b) :
    2*((b 0)^2+(b 1)^2+(b 2)^2)=9*b 0 := by
  have rad := norm3 b C
  rw [h.2] at rad
  norm_num [C, R, div_pow, mul_pow] at rad
  linarith only [rad, on_plane h]

theorem side_anchor : side lastX := by
  intro b h
  rw [norm3]
  norm_num [blueOut, lastX]
  linarith only [coordinate_cost h, on_plane h]

theorem smooth_anchor : smooth lastX := by
  intro b h
  constructor
  · rintro ⟨j,rfl⟩
    have t := on_plane h
    norm_num [N, lastX] at t ⊢
    linarith only [t]
  intro h1
  have d := side_anchor h
  rw [h1, sub_self, mul_zero] at d
  rw [dist_eq_zero.mp (sq_eq_zero_iff.mp d)]
  refine ⟨3, ?_⟩
  ext i
  fin_cases i <;> norm_num [blueOut, N]

theorem depth_anchor : depth lastX := by
  intro b h hz
  have hp := on_plane h
  have h1 : b 1=4-b 0 := by linarith only [hp, hz]
  have v := coordinate_cost h
  rw [h1, hz] at v
  have z : (lastX b-1)*(lastX b-17/8)=0 := by
    unfold lastX
    linarith only [v]
  exact (mul_eq_zero.mp z).imp sub_eq_zero.mp sub_eq_zero.mp

theorem side_iff (g : V → ℝ) : side g ↔ Set.EqOn g lastX circle := by
  constructor
  · intro s b h
    linarith only [s (b:=b) h, side_anchor (b:=b) h]
  intro agree b h
  rw [agree (show b∈circle from h)]
  exact side_anchor h

/-- Keeping all three uses of the position is equivalent to agreement
    on exactly the collision circle when other definitions are fixed. -/
theorem uses_iff (g : V → ℝ) : uses g ↔ Set.EqOn g lastX circle := by
  refine ⟨fun h => (side_iff g).mp h.1, fun agree => ⟨(side_iff g).mpr agree, ?_, ?_⟩⟩
  · intro b h
    rw [agree (show b∈circle from h)]
    exact smooth_anchor h
  intro b h z
  rw [agree (show b∈circle from h)]
  exact depth_anchor h z

theorem use_handoff_iff (needed : Set V) :
    (∀ g : V → ℝ, uses g → Set.EqOn g lastX needed) ↔ needed ⊆ circle := by
  simp only [uses_iff, fixed_iff]

theorem this_edit_iff (needed : Set V) :
    Set.EqOn Meaning.OnPlane lastX needed ↔ needed ⊆ plane :=
  ⟨fun a b h => (Meaning.on_plane_iff b).mp (a h),
   fun a b h => (Meaning.on_plane_iff b).mpr (a h)⟩

theorem original_break :
    uses Meaning.OnPlane ∧ Set.EqOn Meaning.OnPlane lastX plane ∧
      ¬ Set.EqOn Meaning.OnPlane lastX Set.univ ∧
      lastX (0 : V)=0 ∧ Meaning.OnPlane (0 : V)= -9 := by
  refine ⟨(uses_iff _).mpr (fun {b} h => Meaning.on_circle b h),
    (this_edit_iff plane).mpr (Set.Subset.refl _), ?_, Meaning.at_zero⟩
  intro h
  exact Meaning.changed_function (funext (fun b => h (Set.mem_univ b)))

end WindowBridge.RoomB
