import Candidate

noncomputable section
namespace WindowBridge.Selected0
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + (((((2 : ℝ) * _z) - (1 : ℝ)) ^ 2) / (1000 : ℝ))) + (((((((2 : ℝ) * _x) + ((2 : ℝ) * _y)) + _z) - (9 : ℝ)) * (_x - _y)) / (7 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (3 / 100) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 1000) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 250))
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

end WindowBridge.Selected0

namespace WindowBridge.Selected1
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + (((((2 : ℝ) * _z) - (1 : ℝ)) ^ 2) / (900 : ℝ))) + (((((((2 : ℝ) * _x) + ((2 : ℝ) * _y)) + _z) - (9 : ℝ)) * (_x - _y)) / (7 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (3 / 100) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 1000) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 250))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((289 / 900)*(v 0)^0*(v 1)^0 + (-34 / 225)*(v 0)^0*(v 1)^1 + (4 / 225)*(v 0)^0*(v 1)^2 + (-34 / 225)*(v 0)^1*(v 1)^0 + (8 / 225)*(v 0)^1*(v 1)^1 + (4 / 225)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(4 / 225),(4 / 225),(0),(8 / 225),(0),(0),(-34 / 225),(-34 / 225),(0),(289 / 900),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem region : ¬ location u := by
  have h : onCircle !₂[(185 / 52),(77 / 52),(-14 / 13)] := (exact_on_plane _ (by norm_num [InPlane])).mp (by norm_num [CircleOnly,lastX])
  intro h₁
  have v := h₁ _ h
  norm_num [u,returned] at v

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => region h.2.2

end WindowBridge.Selected1

namespace WindowBridge.Selected2
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + (((((27 : ℝ) - ((8 : ℝ) * _x)) - ((2 : ℝ) * _z)) * ((7 : ℝ) + ((2 : ℝ) * _z))) / (8100 : ℝ))) + (((53 : ℝ) * ((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2))) / (4500 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(3),(1),(1)]| ≤ (3 / 100)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 1000) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 250))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-1042 / 1125)*(v 0)^0*(v 1)^0 + (4373 / 10125)*(v 0)^0*(v 1)^1 + (-493 / 8100)*(v 0)^0*(v 1)^2 + (37277 / 81000)*(v 0)^1*(v 1)^0 + (-106 / 1125)*(v 0)^1*(v 1)^1 + (-461 / 8100)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-461 / 8100),(-493 / 8100),(0),(-106 / 1125),(0),(0),(37277 / 81000),(4373 / 10125),(0),(-1042 / 1125),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^1*bb^0 + (1)*aa^0*bb^1)) (fun aa bb => ((34 / 25)*aa^2*bb^0 + (12 / 5)*aa^1*bb^1 + (2)*aa^0*bb^2)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((34 / 25)*a^2*b^0 + (12 / 5)*a^1*b^1 + (2)*a^0*b^2) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((16 / 25)*aa^2*bb^0 + (32 / 25)*aa^1*bb^1 + (24 / 25)*aa^0*bb^2)) 2 ?_ ?_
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
    (0 : ℝ) ≤ ((16 / 25)*a^2*b^0 + (32 / 25)*a^1*b^1 + (24 / 25)*a^0*b^2) := by positivity
    _ = _ := by ring

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((-1)*aa^1*bb^0 + (1)*aa^0*bb^1)) (fun aa bb => ((34 / 25)*aa^2*bb^0 + (-12 / 5)*aa^1*bb^1 + (2)*aa^0*bb^2)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((136 / 25)*a^2*b^0 + (16 / 25)*a^1*b^1 + (24 / 25)*a^0*b^2) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((24 / 25)*a^2*b^0 + (16 / 5)*a^1*b^1 + (8)*a^0*b^2) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((16 / 25)*aa^2*bb^0 + (-32 / 25)*aa^1*bb^1 + (24 / 25)*aa^0*bb^2)) 2 ?_ ?_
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
    (0 : ℝ) ≤ ((64 / 25)*a^2*b^0 + (8 / 25)*a^0*b^2) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((8 / 25)*a^2*b^0 + (32 / 25)*a^1*b^1 + (96 / 25)*a^0*b^2) := by positivity
    _ = _ := by ring

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected2

namespace WindowBridge.Selected3
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (1 : ℝ))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(3),(1),(1)]| ≤ (3 / 100)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 1000) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 250))
theorem readings : ¬ (observed u) := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((1)*(v 0)^0*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(0),(0),(0),(1),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem region : ¬ location u := by
  have h : onCircle !₂[(2),(2),(1)] := (exact_on_plane _ (by norm_num [InPlane])).mp (by norm_num [CircleOnly,lastX])
  intro h₁
  have v := h₁ _ h
  norm_num [u,returned] at v

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => readings h.1

end WindowBridge.Selected3

/- Independent controls. Each returned formula above is identified by
   its workbench source and the frozen job bytes in verification.json. -/
namespace WindowBridge.Recipient
open CollisionRing RoomA RoomA.Budget RoomA.Band

/-- The regenerated observation interval and ring condition are exactly
    the premises of the sharp interpolation theorem on this request. -/
theorem assumptions (u : V → ℝ) :
    Selected0.consistent u ↔ Fits u (1/100) (3/2000) (1/400) := by
  change ((-1/1000 ≤ u testPoint ∧ u testPoint ≤ 1/250) ∧
    QuadraticOn planeSet u ∧ ∀ v, onCircle v → |u v| ≤ 1/100) ↔ _
  unfold Fits
  constructor
  · rintro ⟨⟨l,h⟩,q,c⟩
    exact ⟨q,c,abs_le.mpr ⟨by linarith,by linarith⟩⟩
  · rintro ⟨q,c,e⟩
    obtain ⟨l,h⟩ := abs_le.mp e
    exact ⟨⟨by linarith,by linarith⟩,q,c⟩

theorem possible (y : ℝ) :
    (∃ u, Selected0.consistent u ∧ u nextPoint = y) ↔
      -83/3600 ≤ y ∧ y ≤ 11/360 := by
  simp only [assumptions]
  rw [target_range (by norm_num) (by norm_num), abs_le]
  constructor <;> rintro ⟨h,l⟩ <;> constructor <;> linarith

theorem same_equation :
    Selected0.consistent = Selected1.consistent ∧
    Selected0.consistent = Selected2.consistent ∧
    Selected0.consistent = Selected3.consistent := ⟨rfl,rfl,rfl⟩

theorem at_requirement :
    Selected0.u nextPoint = 1/1000 ∧ Selected1.u nextPoint = 1/900 ∧
    Selected2.u nextPoint = 11/360 ∧ Selected3.u nextPoint = 1 := by
  norm_num [nextPoint,Selected0.u,Selected0.returned,Selected1.u,Selected1.returned,
    Selected2.u,Selected2.returned,Selected3.u,Selected3.returned]

/-- The added term is harmless exactly on the inputs it vanishes on.
    Removing it is a valid rewrite on this plane. -/
theorem plane_rewrite (b : V) (hp : InPlane b) :
    Selected0.u b = (2*b 2-1)^2/1000 := by
  unfold InPlane at hp
  unfold Selected0.u Selected0.returned
  rw [hp]
  ring

theorem off_plane :
    let b : V := !₂[1,0,0]
    ¬ InPlane b ∧ Selected0.u b - (2*b 2-1)^2/1000 = -1 := by
  norm_num [InPlane,Selected0.u,Selected0.returned]

theorem distinct_answers :
    (∃ u, Selected0.consistent u ∧ |u nextPoint| ≤ 3/100) ∧
    (∃ u, Selected0.consistent u ∧ 3/100 < |u nextPoint|) := by
  refine ⟨⟨_,Selected0.evidence,Selected0.target⟩,
    ⟨Selected2.u,Selected2.evidence,lt_of_not_ge Selected2.target⟩⟩

end WindowBridge.Recipient
