import Candidate

noncomputable section
namespace WindowBridge.Selected0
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

end WindowBridge.Selected0

namespace WindowBridge.Selected1
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((2 : ℝ) * _z) - (1 : ℝ)) ^ 2) / (900 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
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

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + (((((27 : ℝ) - ((8 : ℝ) * _x)) - ((2 : ℝ) * _z)) * ((7 : ℝ) + ((2 : ℝ) * _z))) / (8100 : ℝ))) + (((4 : ℝ) * ((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2))) / (225 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(3),(1),(1)]| ≤ (1 / 25)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-1271 / 900)*(v 0)^0*(v 1)^0 + (1312 / 2025)*(v 0)^0*(v 1)^1 + (-184 / 2025)*(v 0)^0*(v 1)^2 + (1424 / 2025)*(v 0)^1*(v 1)^0 + (-32 / 225)*(v 0)^1*(v 1)^1 + (-176 / 2025)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-176 / 2025),(-184 / 2025),(0),(-32 / 225),(0),(0),(1424 / 2025),(1312 / 2025),(0),(-1271 / 900),?_⟩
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

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((1 : ℝ) - _z) / (2 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-4)*(v 0)^0*(v 1)^0 + (1)*(v 0)^0*(v 1)^1 + (1)*(v 0)^1*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(1),(1),(0),(-4),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := |e blueOut| ≤ (1 / 100) ∧ |e other| ≤ (1 / 100)
theorem region : location u := by
  norm_num [location,u,returned,blueOut,other]

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected3

namespace WindowBridge.Selected4
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((1 : ℝ) - _z) / (2 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-4)*(v 0)^0*(v 1)^0 + (1)*(v 0)^0*(v 1)^1 + (1)*(v 0)^1*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(1),(1),(0),(-4),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem region : ¬ location u := by
  have h : onCircle !₂[(9 / 2),(0),(0)] := (exact_on_plane _ (by norm_num [InPlane])).mp (by norm_num [CircleOnly,lastX])
  intro h₁
  have v := h₁ _ h
  norm_num [u,returned] at v

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => region h.2.2

end WindowBridge.Selected4

namespace WindowBridge.Selected5
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2)) * (_z - (1 : ℝ))))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-648)*(v 0)^0*(v 1)^0 + (450)*(v 0)^0*(v 1)^1 + (-112)*(v 0)^0*(v 1)^2 + (10)*(v 0)^0*(v 1)^3 + (486)*(v 0)^1*(v 1)^0 + (-217)*(v 0)^1*(v 1)^1 + (26)*(v 0)^1*(v 1)^2 + (-121)*(v 0)^2*(v 1)^0 + (26)*(v 0)^2*(v 1)^1 + (10)*(v 0)^3*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : ¬ QuadraticOn planeSet u := by
  rintro ⟨a,b,c,d,e,f,g,h,i,j,q⟩
  have h0 := q !₂[(0),(0),(9)] (by norm_num [planeSet,InPlane])
  have h1 := q !₂[(1),(0),(7)] (by norm_num [planeSet,InPlane])
  have h2 := q !₂[(2),(0),(5)] (by norm_num [planeSet,InPlane])
  have h3 := q !₂[(3),(0),(3)] (by norm_num [planeSet,InPlane])
  norm_num [u,returned] at h0 h1 h2 h3
  linarith only [h0,h1,h2,h3]

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => shape h.2.1

end WindowBridge.Selected5

namespace WindowBridge.Selected6
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + ((((((2 : ℝ) * _x) + ((2 : ℝ) * _y)) + _z) - (9 : ℝ)) * (_x ^ 3)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = (0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(0),(0),(0),(0),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

theorem region : location u := by
  intro v hv
  have hp := (plane_iff v).mpr hv.1
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith
  have eq : u v = (0) * rate v := by
    rw [projected _ hp,rate,hz]
    ring
  rw [eq,rate_ring hv]
  norm_num

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected6

namespace WindowBridge.Selected7
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2)) / (100 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-81 / 100)*(v 0)^0*(v 1)^0 + (9 / 25)*(v 0)^0*(v 1)^1 + (-1 / 20)*(v 0)^0*(v 1)^2 + (81 / 200)*(v 0)^1*(v 1)^0 + (-2 / 25)*(v 0)^1*(v 1)^1 + (-1 / 20)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-1 / 20),(-1 / 20),(0),(-2 / 25),(0),(0),(81 / 200),(9 / 25),(0),(-81 / 100),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

theorem region : location u := by
  intro v hv
  have hp := (plane_iff v).mpr hv.1
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith
  have eq : u v = (1 / 100) * rate v := by
    rw [projected _ hp,rate,hz]
    ring
  rw [eq,rate_ring hv]
  norm_num

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected7

namespace WindowBridge.Selected8
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (_x / (2 : ℝ))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (_e : V → ℝ) : Prop := True
theorem readings : observed u := by
  exact True.intro

def consistent (e : V → ℝ) : Prop := observed e
theorem evidence : consistent u := by
  exact readings

end WindowBridge.Selected8

namespace WindowBridge.Selected9
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + ((1 : ℝ) / (40 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100)) ∧ ((-1 / 25) ≤ e !₂[(3),(1),(1)] ∧ e !₂[(3),(1),(1)] ≤ (1 / 25))
theorem readings : ¬ (observed u) := by
  norm_num [observed,u,returned]

def consistent (e : V → ℝ) : Prop := observed e
theorem evidence : ¬ (consistent u) := by
  exact readings

end WindowBridge.Selected9

namespace WindowBridge.Selected10
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((1 : ℝ) - _z) / (2 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(4),(1),(-1)]| ≤ (1 / 25)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-4)*(v 0)^0*(v 1)^0 + (1)*(v 0)^0*(v 1)^1 + (1)*(v 0)^1*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(1),(1),(0),(-4),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := |e blueOut| ≤ (1 / 100) ∧ |e other| ≤ (1 / 100)
theorem region : location u := by
  norm_num [location,u,returned,blueOut,other]

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected10

namespace WindowBridge.Selected11
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2)) / (50 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(3),(1),(1)]| ≤ (1 / 25)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : ¬ (observed u) := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-81 / 50)*(v 0)^0*(v 1)^0 + (18 / 25)*(v 0)^0*(v 1)^1 + (-1 / 10)*(v 0)^0*(v 1)^2 + (81 / 100)*(v 0)^1*(v 1)^0 + (-4 / 25)*(v 0)^1*(v 1)^1 + (-1 / 10)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-1 / 10),(-1 / 10),(0),(-4 / 25),(0),(0),(81 / 100),(18 / 25),(0),(-81 / 50),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

theorem region : location u := by
  intro v hv
  have hp := (plane_iff v).mpr hv.1
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith
  have eq : u v = (1 / 50) * rate v := by
    rw [projected _ hp,rate,hz]
    ring
  rw [eq,rate_ring hv]
  norm_num

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => readings h.1

end WindowBridge.Selected11

namespace WindowBridge.Selected12
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + ((1 : ℝ) / (100 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((1 / 100)*(v 0)^0*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(0),(0),(0),(1 / 100),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^2*bb^0 + (8 / 5)*aa^1*bb^1 + (1)*aa^0*bb^2)) (fun aa bb => ((2)*aa^0*bb^0)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((2)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  intro a b _ _
  dsimp only
  rw [projected _ (plane _ _)]
  norm_num

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^2*bb^0 + (-8 / 5)*aa^1*bb^1 + (1)*aa^0*bb^2)) (fun aa bb => ((2)*aa^0*bb^0)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((2)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  intro a b _ _
  dsimp only
  rw [projected _ (plane _ _)]
  norm_num

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected12

namespace WindowBridge.Selected13
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (_x / (2 : ℝ))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(2),(2),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = (0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(0),(0),(0),(0),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

theorem region : location u := by
  intro v hv
  have hp := (plane_iff v).mpr hv.1
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith
  have eq : u v = (0) * rate v := by
    rw [projected _ hp,rate,hz]
    ring
  rw [eq,rate_ring hv]
  norm_num

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected13

namespace WindowBridge.Selected14
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + ((1 : ℝ) / (100 : ℝ))) - (((_x - _y) ^ 2) / (2000 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((1 / 100)*(v 0)^0*(v 1)^0 + (-1 / 2000)*(v 0)^0*(v 1)^2 + (1 / 1000)*(v 0)^1*(v 1)^1 + (-1 / 2000)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-1 / 2000),(-1 / 2000),(0),(1 / 1000),(0),(0),(0),(0),(0),(1 / 100),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((3919 / 2000)*aa^4*bb^0 + (6481 / 1000)*aa^3*bb^1 + (18159 / 2000)*aa^2*bb^2 + (32 / 5)*aa^1*bb^3 + (2)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((3919 / 2000)*a^4*b^0 + (6481 / 1000)*a^3*b^1 + (18159 / 2000)*a^2*b^2 + (32 / 5)*a^1*b^3 + (2)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((-1)*aa^1*bb^0 + (1)*aa^0*bb^1)) (fun aa bb => ((81 / 2000)*aa^0*bb^0)) 2 ?_ ?_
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
    (0 : ℝ) ≤ ((81 / 2000)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((3919 / 2000)*aa^4*bb^0 + (-6481 / 1000)*aa^3*bb^1 + (18159 / 2000)*aa^2*bb^2 + (-32 / 5)*aa^1*bb^3 + (2)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((3919 / 125)*a^4*b^0 + (1357 / 125)*a^3*b^1 + (2787 / 500)*a^2*b^2 + (77 / 250)*a^1*b^3 + (79 / 500)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((79 / 500)*a^4*b^0 + (239 / 250)*a^3*b^1 + (3759 / 500)*a^2*b^2 + (64 / 5)*a^1*b^3 + (32)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^1*bb^0 + (1)*aa^0*bb^1)) (fun aa bb => ((81 / 2000)*aa^0*bb^0)) 2 ?_ ?_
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
    (0 : ℝ) ≤ ((81 / 2000)*a^0*b^0) := by positivity
    _ = _ := by ring

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected14

namespace WindowBridge.Selected15
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + (((((((9 : ℝ) * _x) / (2 : ℝ)) - (_x ^ 2)) - (_y ^ 2)) - (_z ^ 2)) / (101 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : ¬ (|u !₂[(1 / 7),(5 / 3),(113 / 21)]| ≤ (1 / 25)) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100)) ∧ ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-81 / 101)*(v 0)^0*(v 1)^0 + (36 / 101)*(v 0)^0*(v 1)^1 + (-5 / 101)*(v 0)^0*(v 1)^2 + (81 / 202)*(v 0)^1*(v 1)^0 + (-8 / 101)*(v 0)^1*(v 1)^1 + (-5 / 101)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-5 / 101),(-5 / 101),(0),(-8 / 101),(0),(0),(81 / 202),(36 / 101),(0),(-81 / 101),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (0)

theorem region : location u := by
  intro v hv
  have hp := (plane_iff v).mpr hv.1
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at hp; linarith
  have eq : u v = (1 / 101) * rate v := by
    rw [projected _ hp,rate,hz]
    ring
  rw [eq,rate_ring hv]
  norm_num

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected15

namespace WindowBridge.Selected16
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (_x / (2 : ℝ))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100)) ∧ ((1) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1))
theorem readings : ¬ (observed u) := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = (0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(0),(0),(0),(0),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := |e blueOut| ≤ (1 / 100) ∧ |e other| ≤ (1 / 100)
theorem region : location u := by
  norm_num [location,u,returned,blueOut,other]

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : ¬ (consistent u) := by
  exact fun h => readings h.1

end WindowBridge.Selected16

namespace WindowBridge.Selected17
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := (((_x / (2 : ℝ)) + ((1 : ℝ) / (9999 : ℝ))) + ((_z - (1 : ℝ)) / (510 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((13417 / 849915)*(v 0)^0*(v 1)^0 + (-1 / 255)*(v 0)^0*(v 1)^1 + (-1 / 255)*(v 0)^1*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(0),(0),(0),(0),(0),(0),(-1 / 255),(-1 / 255),(0),(13417 / 849915),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((111689 / 169983)*aa^4*bb^0 + (1967006 / 849915)*aa^3*bb^1 + (5224084 / 1416525)*aa^2*bb^2 + (2446958 / 849915)*aa^1*bb^3 + (10099 / 9999)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((111689 / 169983)*a^4*b^0 + (1967006 / 849915)*a^3*b^1 + (5224084 / 1416525)*a^2*b^2 + (2446958 / 849915)*a^1*b^3 + (10099 / 9999)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((228277 / 169983)*aa^4*bb^0 + (694490 / 169983)*aa^3*bb^1 + (7694624 / 1416525)*aa^2*bb^2 + (2992498 / 849915)*aa^1*bb^3 + (9899 / 9999)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((228277 / 169983)*a^4*b^0 + (694490 / 169983)*a^3*b^1 + (7694624 / 1416525)*a^2*b^2 + (2992498 / 849915)*a^1*b^3 + (9899 / 9999)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((111689 / 169983)*aa^4*bb^0 + (-1967006 / 849915)*aa^3*bb^1 + (5224084 / 1416525)*aa^2*bb^2 + (-2446958 / 849915)*aa^1*bb^3 + (10099 / 9999)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((1787024 / 169983)*a^4*b^0 + (2134192 / 849915)*a^3*b^1 + (3894016 / 1416525)*a^2*b^2 + (1547048 / 4249575)*a^1*b^3 + (40396 / 249975)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((40396 / 249975)*a^4*b^0 + (3946808 / 4249575)*a^3*b^1 + (6293776 / 1416525)*a^2*b^2 + (7893616 / 849915)*a^1*b^3 + (161584 / 9999)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((228277 / 169983)*aa^4*bb^0 + (-694490 / 169983)*aa^3*bb^1 + (7694624 / 1416525)*aa^2*bb^2 + (-2992498 / 849915)*aa^1*bb^3 + (9899 / 9999)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((3652432 / 169983)*a^4*b^0 + (1748944 / 169983)*a^3*b^1 + (6984896 / 1416525)*a^2*b^2 + (3892408 / 4249575)*a^1*b^3 + (39596 / 249975)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((39596 / 249975)*a^4*b^0 + (1492648 / 4249575)*a^3*b^1 + (4585136 / 1416525)*a^2*b^2 + (2985296 / 849915)*a^1*b^3 + (158384 / 9999)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected17

namespace WindowBridge.Selected18
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) + ((((_x + _z) - (3 : ℝ)) ^ 2) / (2000 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((9 / 500)*(v 0)^0*(v 1)^0 + (-3 / 250)*(v 0)^0*(v 1)^1 + (1 / 500)*(v 0)^0*(v 1)^2 + (-3 / 500)*(v 0)^1*(v 1)^0 + (1 / 500)*(v 0)^1*(v 1)^1 + (1 / 2000)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(1 / 2000),(1 / 500),(0),(1 / 500),(0),(0),(-3 / 500),(-3 / 250),(0),(9 / 500),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((2081 / 2000)*aa^4*bb^0 + (1681 / 500)*aa^3*bb^1 + (2361 / 500)*aa^2*bb^2 + (16 / 5)*aa^1*bb^3 + (1)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((2081 / 2000)*a^4*b^0 + (1681 / 500)*a^3*b^1 + (2361 / 500)*a^2*b^2 + (16 / 5)*a^1*b^3 + (1)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((1919 / 2000)*aa^4*bb^0 + (1519 / 500)*aa^3*bb^1 + (2199 / 500)*aa^2*bb^2 + (16 / 5)*aa^1*bb^3 + (1)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((1919 / 2000)*a^4*b^0 + (1519 / 500)*a^3*b^1 + (2199 / 500)*a^2*b^2 + (16 / 5)*a^1*b^3 + (1)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((2081 / 2000)*aa^4*bb^0 + (-1681 / 500)*aa^3*bb^1 + (2361 / 500)*aa^2*bb^2 + (-16 / 5)*aa^1*bb^3 + (1)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((2081 / 125)*a^4*b^0 + (32 / 5)*a^3*b^1 + (879 / 250)*a^2*b^2 + (16 / 25)*a^1*b^3 + (401 / 2000)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((401 / 2000)*a^4*b^0 + (241 / 250)*a^3*b^1 + (561 / 125)*a^2*b^2 + (32 / 5)*a^1*b^3 + (16)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
  refine restore_square _ (fun aa bb => ((1)*aa^0*bb^0)) (fun aa bb => ((1919 / 2000)*aa^4*bb^0 + (-1519 / 500)*aa^3*bb^1 + (2199 / 500)*aa^2*bb^2 + (-16 / 5)*aa^1*bb^3 + (1)*aa^0*bb^4)) 0 ?_ ?_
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
    (0 : ℝ) ≤ ((1919 / 125)*a^4*b^0 + (32 / 5)*a^3*b^1 + (1041 / 250)*a^2*b^2 + (16 / 25)*a^1*b^3 + (239 / 2000)*a^0*b^4) := by positivity
    _ = _ := by ring
  intro a b ha hb
  calc
    (0 : ℝ) ≤ ((239 / 2000)*a^4*b^0 + (79 / 250)*a^3*b^1 + (399 / 125)*a^2*b^2 + (32 / 5)*a^1*b^3 + (16)*a^0*b^4) := by positivity
    _ = _ := by ring

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected18

namespace WindowBridge.Selected19
open CollisionRing RoomA RoomA.Budget RoomA.Band Candidate
set_option maxHeartbeats 4200000

def returned (_x _y _z : ℝ) : ℝ := ((_x / (2 : ℝ)) - (((((2 : ℝ) * _z) - (1 : ℝ)) ^ 2) / (1000 : ℝ)))
def u (v : V) : ℝ := returned (v 0) (v 1) (v 2) - v 0 / 2

theorem target : |u !₂[(3),(1),(1)]| ≤ (1 / 25) := by
  norm_num [u,returned]

def observed (e : V → ℝ) : Prop := ((-1 / 100) ≤ e !₂[(4),(0),(1)] ∧ e !₂[(4),(0),(1)] ≤ (1 / 100))
theorem readings : observed u := by
  norm_num [observed,u,returned]

theorem projected (v : V) (h : InPlane v) : u v = ((-289 / 1000)*(v 0)^0*(v 1)^0 + (17 / 125)*(v 0)^0*(v 1)^1 + (-2 / 125)*(v 0)^0*(v 1)^2 + (17 / 125)*(v 0)^1*(v 1)^0 + (-4 / 125)*(v 0)^1*(v 1)^1 + (-2 / 125)*(v 0)^2*(v 1)^0) := by
  have hz : v 2 = 9-2*v 0-2*v 1 := by unfold InPlane at h; linarith
  rw [u,hz]
  unfold returned
  ring

theorem shape : QuadraticOn planeSet u := by
  refine ⟨(-2 / 125),(-2 / 125),(0),(-4 / 125),(0),(0),(17 / 125),(17 / 125),(0),(-289 / 1000),?_⟩
  intro v hv
  rw [projected v hv]
  ring

def location (e : V → ℝ) : Prop := ∀ v, onCircle v → |e v| ≤ (1 / 100)

theorem wedgePosPlus : Good (fun a b => (den a b)^2 * ((1 / 100) + u (ray a b))) := by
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

theorem wedgePosMinus : Good (fun a b => (den a b)^2 * ((1 / 100) - u (ray a b))) := by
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

theorem wedgeNegPlus : Good (fun a b => (den a (-b))^2 * ((1 / 100) + u (ray a (-b)))) := by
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

theorem wedgeNegMinus : Good (fun a b => (den a (-b))^2 * ((1 / 100) - u (ray a (-b)))) := by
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

theorem region : location u := by
  apply (band_iff u _).mpr
  intro a b ha hb
  exact ⟨⟨wedgePosPlus a b ha hb,wedgePosMinus a b ha hb⟩,
    ⟨wedgeNegPlus a b ha hb,wedgeNegMinus a b ha hb⟩⟩

def consistent (e : V → ℝ) : Prop := observed e ∧ QuadraticOn planeSet e ∧ location e
theorem evidence : consistent u := by
  exact ⟨readings,shape,region⟩

end WindowBridge.Selected19
