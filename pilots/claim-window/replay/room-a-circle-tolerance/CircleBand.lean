import ProbeLimits

/- Replacement hypothesis for the PAL plane experiment.
   u is the signed error of one function throughout the plane.
   The bound on the WHOLE circle is an input. No finite sample is
   silently promoted to this bound. -/
noncomputable section
namespace WindowBridge.RoomA.Band
open CollisionRing
open Budget

def Fits (u : V → ℝ) (η m ε : ℝ) : Prop :=
  QuadraticOn planeSet u ∧ (∀ v, onCircle v → |u v| ≤ η) ∧ |u testPoint - m| ≤ ε

def chordPoint (x : ℝ) : V := !₂[x,4-x,1]

theorem chord_plane (x : ℝ) : InPlane (chordPoint x) := by
  norm_num [InPlane, chordPoint]
  ring

/-- Coordinates chosen so that the two depth-one circle points have
    (X,Y) = (3,1) and (-3,1). -/
def X (v : V) := (27-8*v 0-2*v 2)/3
def Y (v : V) := 2*v 2-1
def T (v : V) := X v * (8+Y v)/27
def rate (v : V) := 9*v 0/2-((v 0)^2+(v 1)^2+(v 2)^2)

theorem rate_on_plane {v : V} (p : InPlane v) : rate v = -D v/2 := by
  unfold InPlane at p
  rw [D,CircleOnly,lastX,p,rate]
  ring

theorem rate_ring {v : V} (h : onCircle v) : rate v = 0 := by
  rw [rate_on_plane ((plane_iff v).mpr h.1), D, on_circle v h]
  ring

theorem coordinates {v : V} (h : onCircle v) : (X v)^2+(Y v)^2=10 := by
  have p := (plane_iff v).mpr h.1
  have eq : v 1 = (9-2*v 0-v 2)/2 := by unfold InPlane at p; linarith
  have z := rate_ring h
  rw [rate,eq] at z
  unfold X Y
  linarith

theorem square_identity {v : V} (h : onCircle v) :
    729*(1-(T v)^2) = (Y v-1)^2*((Y v+9)^2+8) := by
  have q : (X v)^2 = 10-(Y v)^2 := by linarith [coordinates h]
  rw [T,div_pow,mul_pow,q]
  ring

theorem bounded {v : V} (h : onCircle v) : |T v| ≤ 1 := by
  have nonneg : 0 ≤ (Y v-1)^2*((Y v+9)^2+8) := by positivity
  apply abs_le_of_sq_le_sq _ zero_le_one
  linarith [square_identity h]

theorem anchor_values :
    T blueOut = 1 ∧ T other = -1 ∧ T testPoint = -7/9 ∧ rate testPoint = 1 := by
  norm_num [T, X, Y, rate, blueOut, other, testPoint]

/-- Assign a and b independently at the two circle endpoints, and s at
    the source. The last term vanishes on the entire circle. -/
def extend (a b s : ℝ) (v : V) : ℝ :=
  (a+b)/2 + (a-b)/2*T v + (s-(a+8*b)/9)*rate v

theorem extend_quadratic (a b s : ℝ) : QuadraticOn planeSet (extend a b s) := by
  let k := s-(a+8*b)/9
  let t := (a-b)/2
  refine ⟨-k, -k, -k-4*t/81, 0, -16*t/81, 0, 9*k/2-56*t/81, 0, 40*t/81,
    (a+b)/2+7*t/3, ?_⟩
  intro v _
  unfold extend T X Y rate k t
  ring

theorem reads (a b s : ℝ) :
    extend a b s blueOut = a ∧ extend a b s other = b ∧ extend a b s testPoint = s := by
  obtain ⟨a₁,a₂,a₃,a₄⟩ := anchor_values
  have h₁ := rate_ring Budget.marks.1
  have h₂ := rate_ring Budget.marks.2.2.1
  unfold extend
  rw [a₁,a₂,a₃,a₄,h₁,h₂]
  constructor
  · ring
  constructor <;> ring

theorem extend_fits {a b s η m ε : ℝ} (ha : |a| ≤ η) (hb : |b| ≤ η)
    (hs : |s-m| ≤ ε) : Fits (extend a b s) η m ε := by
  refine ⟨extend_quadratic a b s, ?_, by rwa [(reads a b s).2.2]⟩
  intro v hv
  have lo : 0 ≤ (1-T v)/2 := by linarith [(abs_le.mp (bounded hv)).2]
  have hi : 0 ≤ (1+T v)/2 := by linarith [(abs_le.mp (bounded hv)).1]
  have blend : extend a b s v = ((1+T v)/2)*a + ((1-T v)/2)*b := by
    rw [extend,rate_ring hv]
    ring
  rw [blend]
  refine (abs_add_le _ _).trans ?_
  rw [abs_mul, abs_mul, abs_of_nonneg hi, abs_of_nonneg lo]
  calc
    _ ≤ ((1+T v)/2)*η + ((1-T v)/2)*η :=
      add_le_add (mul_le_mul_of_nonneg_left ha hi) (mul_le_mul_of_nonneg_left hb lo)
    _ = _ := by ring

/-- All three readings can vary independently within their stated bands,
    even when the uniform circle bound has infinitely many constraints. -/
theorem triple {a b s η m ε : ℝ} :
    (∃ u, Fits u η m ε ∧ u blueOut = a ∧ u other = b ∧ u testPoint = s) ↔
    |a| ≤ η ∧ |b| ≤ η ∧ |s-m| ≤ ε := by
  constructor
  · rintro ⟨u,h,rfl,rfl,rfl⟩
    exact ⟨h.2.1 _ Budget.marks.1, h.2.1 _ Budget.marks.2.2.1, h.2.2⟩
  · rintro ⟨ha,hb,hs⟩
    exact ⟨_,extend_fits ha hb hs,reads _ _ _⟩

end WindowBridge.RoomA.Band
