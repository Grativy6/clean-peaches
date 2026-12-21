import Candidate

noncomputable section
namespace WindowBridge.Selected
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((2 : ℝ) * _z) - (1 : ℝ)) ^ 2) / (1000 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((289 / 1000)*(v 0)^0*(v 1)^0 + (-17 / 125)*(v 0)^0*(v 1)^1 + (2 / 125)*(v 0)^0*(v 1)^2 + (-17 / 125)*(v 0)^1*(v 1)^0 + (4 / 125)*(v 0)^1*(v 1)^1 + (2 / 125)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(2 / 125),(2 / 125),(0),(4 / 125),(0),(0),(-17 / 125),(-17 / 125),(0),(289 / 1000),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((419 / 250)*aa^4*bb^0 + (106 / 25)*aa^3*bb^1 + (111 / 25)*aa^2*bb^2 + (14 / 5)*aa^1*bb^3 + (11 / 10)*aa^0*bb^4)) 0 ?_ ?_
  · intro a b
    by_cases nz : a ≠ 0 ∨ b ≠ 0
    · have hp : 0 < den a b := positive (by simpa using nz)
      rw [projected _ (plane _ _)]
      norm_num [ray]
      field_simp
      unfold den
      ring
    · push Not at nz
      norm_num [nz.1,nz.2,den]
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((419 / 250)*a^4*b^0 + (106 / 25)*a^3*b^1 + (111 / 25)*a^2*b^2 + (14 / 5)*a^1*b^3 + (11 / 10)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((3 / 5)*aa^2*bb^0 + (2)*aa^1*bb^1 + (1)*aa^0*bb^2)) (fun aa bb => ((9 / 10)*aa^0*bb^0)) 0 ?_ ?_
  · intro a b
    by_cases nz : a ≠ 0 ∨ b ≠ 0
    · have hp : 0 < den a b := positive (by simpa using nz)
      rw [projected _ (plane _ _)]
      norm_num [ray]
      field_simp
      unfold den
      ring
    · push Not at nz
      norm_num [nz.1,nz.2,den]
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((9 / 10)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((419 / 250)*aa^4*bb^0 + (-106 / 25)*aa^3*bb^1 + (111 / 25)*aa^2*bb^2 + (-14 / 5)*aa^1*bb^3 + (11 / 10)*aa^0*bb^4)) 0 ?_ ?_
  · intro a b
    by_cases nz : a ≠ 0 ∨ b ≠ 0
    · have hp : 0 < den a (-b) := positive (by simpa using nz)
      rw [projected _ (plane _ _)]
      norm_num [ray]
      field_simp
      unfold den
      ring
    · push Not at nz
      norm_num [nz.1,nz.2,den]
  apply (halves _).mpr
  constructor
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((3352 / 125)*a^4*b^0 + (2464 / 125)*a^3*b^1 + (888 / 125)*a^2*b^2 + (16 / 125)*a^1*b^3 + (22 / 125)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((22 / 125)*a^4*b^0 + (32 / 25)*a^3*b^1 + (264 / 25)*a^2*b^2 + (64 / 5)*a^1*b^3 + (88 / 5)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((3 / 5)*aa^2*bb^0 + (-2)*aa^1*bb^1 + (1)*aa^0*bb^2)) (fun aa bb => ((9 / 10)*aa^0*bb^0)) 0 ?_ ?_
  · intro a b
    by_cases nz : a ≠ 0 ∨ b ≠ 0
    · have hp : 0 < den a (-b) := positive (by simpa using nz)
      rw [projected _ (plane _ _)]
      norm_num [ray]
      field_simp
      unfold den
      ring
    · push Not at nz
      norm_num [nz.1,nz.2,den]
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((9 / 10)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected
