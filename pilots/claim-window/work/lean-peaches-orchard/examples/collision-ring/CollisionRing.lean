import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.Module

/- PAL Physics 00. Two unit masses. Incoming velocities U and 0.
   The supplied unit normal N points from A to B. We work at contact,
   with exact real velocities and unit restitution. No impulse law
   enters the three checks. For the numerical fixture see below. -/
noncomputable section
namespace CollisionRing
open scoped RealInnerProductSpace

section General
variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def kinetic (a b : E) : ℝ := (‖a‖^2 + ‖b‖^2) / 2

def passes (U N a b : E) : Prop :=
  a + b = U ∧ kinetic a b = kinetic U 0 ∧ ⟪b - a, N⟫ = -⟪(0 : E) - U, N⟫

/-- With mB = 1 and B initially at rest, B's final velocity equals
    its impulse in SI numerical coordinates. No fixed sign or size. -/
def normalOnly (N b : E) : Prop := ∃ j : ℝ, b = j • N

def hit (U N : E) := ⟪U,N⟫ • N
def center (U N : E) := (1/2 : ℝ) • (U + hit U N)
def radius (U N : E) := ‖U - hit U N‖ / 2

def locus (U N b : E) : Prop :=
  ⟪b - center U N, N⟫ = 0 ∧ dist b (center U N) = radius U N

variable {U N a b : E}

/-- The independent momentum and separation equations fix the plane. -/
theorem normal_component (p : a + b = U) :
    ⟪b - a,N⟫ = -⟪(0 : E) - U,N⟫ ↔ ⟪b,N⟫ = ⟪U,N⟫ := by
  rw [← p,inner_sub_left,inner_sub_left,inner_add_left,inner_zero_left]
  constructor <;> intro h <;> linarith

theorem plane (unit : ⟪N,N⟫ = 1) :
    ⟪b - center U N,N⟫ = 0 ↔ ⟪b,N⟫ = ⟪U,N⟫ := by
  rw [center,inner_sub_left,real_inner_smul_left,inner_add_left,hit,real_inner_smul_left,unit]
  constructor <;> intro h <;> linarith

/-- After imposing momentum conservation, the two residuals differ by a correction
    proportional to the error in B's normal component. -/
theorem residual (U N b : E) :
    dist b (center U N)^2 - radius U N^2 =
    (kinetic (U-b) b - kinetic U 0) + ⟪U-b,hit U N⟫ := by
  unfold center radius kinetic
  rw [dist_eq_norm,div_pow,norm_zero]
  simp only [← real_inner_self_eq_norm_sq,inner_sub_left,inner_sub_right,
    real_inner_smul_left,real_inner_smul_right,inner_add_left,inner_add_right,
    real_inner_comm U b,real_inner_comm U (hit U N),real_inner_comm b (hit U N)]
  ring

theorem radius_iff (p : ⟪b,N⟫ = ⟪U,N⟫) :
    dist b (center U N) = radius U N ↔ kinetic (U-b) b = kinetic U 0 := by
  have z : ⟪U-b,hit U N⟫ = 0 := by
    rw [hit,real_inner_smul_right,inner_sub_left,p,sub_self,mul_zero]
  have e := residual U N b
  rw [z,add_zero] at e
  have r : 0 ≤ radius U N := div_nonneg (norm_nonneg _) (by norm_num)
  rw [← sq_eq_sq₀ dist_nonneg r]
  constructor <;> intro h <;> linarith

/-- Both directions, for every candidate pair. -/
theorem exact_locus (unit : ⟪N,N⟫ = 1) :
    passes U N a b ↔ a = U-b ∧ locus U N b := by
  constructor
  · rintro ⟨p,k,r⟩
    have h := (normal_component p).mp r
    have q := eq_sub_iff_add_eq.mpr p
    exact ⟨q,(plane unit).mpr h,(radius_iff h).mpr (by rwa [← q])⟩
  rintro ⟨rfl,c,r⟩
  have h := (plane unit).mp c
  have q : U-b+b=U := sub_add_cancel _ _
  exact ⟨q,(radius_iff h).mp r,(normal_component q).mpr h⟩

/-- The normal impulse and the pure velocity swap are opposite
    endpoints of the diameter. Head-on, the diameter may vanish. -/
theorem swap (U N : E) : passes U N 0 U := by
  simp [passes,kinetic,add_comm]

theorem real_hit (unit : ⟪N,N⟫=1) (U : E) : passes U N (U-hit U N) (hit U N) := by
  have h : ⟪hit U N,N⟫ = ⟪U,N⟫ := by rw [hit,real_inner_smul_left,unit,mul_one]
  have m : hit U N-center U N = -(U-center U N) := by unfold center; module
  have w := ((exact_locus unit).mp (swap U N)).2.2
  refine (exact_locus unit).mpr ⟨rfl,(plane unit).mpr h,?_⟩
  rw [dist_eq_norm,m,norm_neg,← dist_eq_norm,w]

theorem impulse_forced (unit : ⟪N,N⟫=1) (ok : passes U N a b)
    {j : ℝ} (line : b=j • N) : j=⟪U,N⟫ := by
  have g := (normal_component ok.1).mp ok.2.2
  rwa [line,real_inner_smul_left,unit,mul_one] at g

theorem frictionless_iff (unit : ⟪N,N⟫=1) :
    passes U N a b ∧ normalOnly N b ↔ a=U-hit U N ∧ b=hit U N := by
  constructor
  · rintro ⟨ok,j,line⟩
    rw [impulse_forced unit ok line] at line
    change b=hit U N at line
    exact ⟨((exact_locus unit).mp ok).1.trans (by rw [line]),line⟩
  rintro ⟨rfl,rfl⟩
  exact ⟨real_hit unit U,⟪U,N⟫,rfl⟩

/-- The excess squared impulse is exactly the squared distance to
    the frictionless solution. -/
theorem excess (unit : ⟪N,N⟫=1) (ok : passes U N a b) :
    ‖b‖^2 = ⟪U,N⟫^2 + dist b (hit U N)^2 := by
  have h := (normal_component ok.1).mp ok.2.2
  rw [dist_eq_norm,norm_sub_sq_real,hit,← real_inner_self_eq_norm_sq (⟪U,N⟫ • N),
    real_inner_smul_left,real_inner_smul_right,real_inner_smul_right,h,unit]
  ring


theorem shortest (unit : ⟪N,N⟫=1) (ok : passes U N a b) :
    ‖hit U N‖ ≤ ‖b‖ ∧ (‖hit U N‖ = ‖b‖ ↔ normalOnly N b) := by
  have e := excess unit (real_hit unit U)
  rw [dist_self,zero_pow (by decide : 2≠0),add_zero] at e
  have k := excess unit ok
  rw [← e] at k
  constructor
  · nlinarith [sq_nonneg (dist b (hit U N)),norm_nonneg b,norm_nonneg (hit U N)]
  constructor
  · intro h
    have z : dist b (hit U N) = 0 := by rw [h] at k; nlinarith
    exact ⟨⟪U,N⟫,dist_eq_zero.mp z⟩
  intro h
  exact congrArg (fun x => ‖x‖) (((frictionless_iff unit).mp ⟨ok,h⟩).2.symm)

end General

/- The board's reference impact, in the original right-handed frame.
   The centers below are contact-time positions, not velocities.
   Positive z points toward the front camera. -/
abbrev V := EuclideanSpace ℝ (Fin 3)

def copperAt : V := !₂[-1,-1,-1/2]
def blueAt : V := 0
def N : V := !₂[2/3,2/3,1/3]
def incoming : V := !₂[9/2,0,0]
def copperOut : V := !₂[5/2,-2,-1]
def blueOut : V := !₂[2,2,1]

def C : V := !₂[13/4,1,1/2]
def R : ℝ := 3*Real.sqrt 5/4

/-- Pure geometry in Blue's velocity space. -/
def onCircle (b : V) := ⟪b-C,N⟫=0 ∧ dist b C=R

theorem dot3 (x y : V) : ⟪x,y⟫ = x 0*y 0 + x 1*y 1 + x 2*y 2 := by
  rw [PiLp.inner_apply,Fin.sum_univ_three]
  simp [mul_comm]

theorem unit_normal : ⟪N,N⟫=1 := by rw [dot3]; norm_num [N]

theorem contact : blueAt - copperAt = (3/2:ℝ) • N ∧ ‖N‖=1 := by
  constructor
  · ext i; fin_cases i <;> norm_num [blueAt,copperAt,N]
  rw [← sq_eq_sq₀ (norm_nonneg _) zero_le_one,← real_inner_self_eq_norm_sq,unit_normal,one_pow]

theorem approach : ⟪incoming,N⟫=3 := by rw [dot3]; norm_num [incoming,N]

theorem initial_energy : kinetic incoming 0 = 81/8 := by
  rw [kinetic,norm_zero,← real_inner_self_eq_norm_sq,dot3]
  norm_num [incoming]

theorem blue_kick : hit incoming N=blueOut := by
  rw [hit,approach]
  ext i; fin_cases i <;> norm_num [N,blueOut]

theorem copper_reaction : incoming-blueOut=copperOut := by
  ext i; fin_cases i <;> norm_num [incoming,blueOut,copperOut]

theorem center_value : center incoming N=C := by
  rw [center,blue_kick]
  ext i; fin_cases i <;> norm_num [incoming,blueOut,C]

theorem Rpos : 0<R := by
  unfold R
  positivity

theorem R_sq : R^2=45/16 := by
  rw [R,div_pow,mul_pow,Real.sq_sqrt (by norm_num : (0:ℝ)≤5)]
  norm_num

theorem radius_value : radius incoming N=R := by
  rw [radius,blue_kick,copper_reaction,
    ← sq_eq_sq₀ (by positivity : 0≤‖copperOut‖/2) Rpos.le,
    R_sq,div_pow,← real_inner_self_eq_norm_sq,dot3]
  norm_num [copperOut]

/-- The three constraints give exactly this circle. Momentum fixes
    Copper uniquely for each admissible Blue velocity. -/
theorem checks_iff (a b : V) :
    passes incoming N a b ↔ a=incoming-b ∧ onCircle b := by
  rw [exact_locus unit_normal,locus,center_value,radius_value,onCircle]

theorem every_point {b : V} (p : onCircle b) :
    passes incoming N (incoming-b) b := (checks_iff _ _).mpr ⟨rfl,p⟩

theorem only_point (b : V) :
    onCircle b ∧ normalOnly N b ↔ b=blueOut := by
  constructor
  · rintro ⟨circle,h⟩
    exact ((frictionless_iff unit_normal).mp ⟨every_point circle,h⟩).2.trans blue_kick
  rintro rfl
  rw [← blue_kick]
  exact ⟨((checks_iff _ _).mp (real_hit unit_normal incoming)).2,⟪incoming,N⟫,rfl⟩

theorem exactly_one : ∃! b, onCircle b ∧ normalOnly N b :=
  ⟨blueOut,(only_point _).mpr rfl,fun _ h => (only_point _).mp h⟩

theorem exactly_one_pair (a b : V) :
    passes incoming N a b ∧ normalOnly N b ↔ a=copperOut ∧ b=blueOut := by
  rw [frictionless_iff unit_normal,blue_kick,copper_reaction]

theorem kick_size {b : V} (p : onCircle b) {j : ℝ} (line : b=j • N) :
    j=3 := (impulse_forced unit_normal (every_point p) line).trans approach

theorem price {b : V} (p : onCircle b) :
    ‖b‖^2=9+dist b blueOut^2 := by
  have e := excess unit_normal (every_point p)
  rw [approach,blue_kick] at e
  norm_num at e
  exact e

/- Coordinates in the circle's own plane. The two displacement
   vectors are orthogonal and have squared length 45/16. -/
def point (s t : ℝ) : V :=
  !₂[(13-5*s)/4, 1+s-3*t/4, 1/2+s/2+3*t/2]

theorem in_plane (s t : ℝ) : ⟪point s t-C,N⟫=0 := by
  rw [dot3]
  norm_num [point,C,N]
  ring

theorem radial (s t : ℝ) :
    dist (point s t) C ^ 2 = 45/16 * (s^2+t^2) := by
  rw [dist_eq_norm,← real_inner_self_eq_norm_sq,dot3]
  norm_num [point,C]
  ring

theorem parameter_test (s t : ℝ) : onCircle (point s t) ↔ s^2+t^2=1 := by
  rw [onCircle,and_iff_right (in_plane s t),← sq_eq_sq₀ dist_nonneg Rpos.le,radial,R_sq]
  constructor <;> intro h <;> linarith

theorem parameter_checks {s t : ℝ} (u : s^2+t^2=1) :
    passes incoming N (incoming-point s t) (point s t) :=
  every_point ((parameter_test s t).mpr u)

def firstCoordinate (b : V) := (13-4*b 0)/5
def secondCoordinate (b : V) := (2*b 2-1-firstCoordinate b)/3

theorem undo (s t : ℝ) :
    firstCoordinate (point s t)=s ∧ secondCoordinate (point s t)=t := by
  constructor <;> norm_num [secondCoordinate,firstCoordinate,point] <;> ring

theorem reconstruct {b : V} (p : ⟪b-C,N⟫=0) :
    point (firstCoordinate b) (secondCoordinate b)=b := by
  rw [dot3] at p
  norm_num [C,N] at p
  ext i
  fin_cases i <;> norm_num [point,secondCoordinate,firstCoordinate] <;> linarith

/-- Every solution comes from exactly one point of the unit circle. -/
theorem parameterize (b : V) :
    onCircle b ↔ ∃! p : ℝ × ℝ, p.1^2+p.2^2=1 ∧ point p.1 p.2=b := by
  constructor
  · intro h
    have z := reconstruct h.1
    refine ⟨(firstCoordinate b,secondCoordinate b),⟨?_,z⟩,?_⟩
    · exact (parameter_test _ _).mp (by rw [z];exact h)
    rintro ⟨s,t⟩ ⟨_,eq⟩
    exact Prod.ext (by rw [← eq, (undo _ _).1]) (by rw [← eq, (undo _ _).2])
  rintro ⟨⟨s,t⟩,⟨u,rfl⟩,_⟩
  exact (parameter_test _ _).mpr u

theorem frictionless_parameter (s t : ℝ) :
    onCircle (point s t) ∧ normalOnly N (point s t) ↔ s=1 ∧ t=0 := by
  have v : point 1 0=blueOut := by ext i;fin_cases i <;> norm_num [point,blueOut]
  rw [only_point,← v]
  constructor
  · intro h
    have f := undo s t
    rw [h] at f
    exact ⟨f.1.symm.trans (undo _ _).1,f.2.symm.trans (undo _ _).2⟩
  rintro ⟨rfl,rfl⟩
  rfl

/-- The velocity swap is exactly opposite the smooth impact. -/
theorem antipodes :
    passes incoming N 0 incoming ∧ ¬normalOnly N incoming ∧
    incoming-C = -(blueOut-C) := by
  refine ⟨swap _ _,?_,?_⟩
  · intro h
    have eq := ((exactly_one_pair _ _).mp ⟨swap _ _,h⟩).2
    have e := congrArg (fun v : V => v 2) eq
    norm_num [incoming,blueOut] at e
  ext i
  fin_cases i <;> norm_num [incoming,C,blueOut]

/-- Same incoming state and same normal. All three pass while
    Blue's depth component is the negative of the physical answer. -/
theorem wrong_way :
    passes incoming N (!₂[5/4,-7/4,1]) (!₂[13/4,7/4,-1]) ∧
    ¬normalOnly N (!₂[13/4,7/4,-1]) := by
  have p := parameter_checks (s:=0) (t:= -1) (by norm_num)
  have a : incoming-point 0 (-1) = !₂[5/4,-7/4,1] := by
    ext i;fin_cases i <;> norm_num [point,incoming]
  have b : point 0 (-1) = !₂[13/4,7/4,-1] := by ext i;fin_cases i <;> norm_num [point]
  rw [a,b] at p
  refine ⟨p,?_⟩
  intro h
  have eq := ((exactly_one_pair _ _).mp ⟨p,h⟩).2
  have e := congrArg (fun v : V => v 2) eq
  norm_num [blueOut] at e

/- A depth-only reader can even get the right answer for the wrong kick. -/
def other : V := !₂[17/4,-1/4,1]

theorem different : other ≠ blueOut := by
  intro h
  have g := congrArg (fun x : V => x 0) h
  norm_num [other,blueOut] at g

/-- Complete classification at the correct measured depth. -/
theorem depth_one (b : V) :
    onCircle b ∧ b 2=1 ↔ b=blueOut ∨ b=other := by
  have q : point 1 0=blueOut := by ext i;fin_cases i <;> norm_num [point,blueOut]
  have r : point (-4/5) (3/5)=other := by ext i;fin_cases i <;> norm_num [point,other]
  constructor
  · rintro ⟨p,z⟩
    obtain ⟨⟨s,t⟩,⟨u,e⟩,_⟩ := (parameterize b).mp p
    change s^2+t^2=1 at u
    change point s t=b at e
    rw [← e] at z ⊢
    norm_num [point] at z
    have y : s=1-3*t := by linarith
    rw [y] at u
    have f : t*(5*t-3)=0 := by linarith
    rcases mul_eq_zero.mp f with h|h
    · left
      rwa [h,show s=1 by linarith]
    right
    rwa [show s= -4/5 by linarith,show t=3/5 by linarith]
  rintro (rfl|rfl)
  · exact ⟨((only_point _).mpr rfl).1,by norm_num [blueOut]⟩
  refine ⟨?_,by norm_num [other]⟩
  rw [← r,parameter_test]
  norm_num

theorem depth_alone_fails :
    ¬∃ read : ℝ → Prop, ∀ b : V, onCircle b → (read (b 2) ↔ normalOnly N b) := by
  rintro ⟨read,a⟩
  obtain ⟨p,z⟩ := (depth_one blueOut).mpr (.inl rfl)
  obtain ⟨q,w⟩ := (depth_one other).mpr (.inr rfl)
  have ok := (a _ p).mpr (((only_point _).mpr rfl).2)
  rw [z,← w] at ok
  exact different ((only_point _).mp ⟨q,(a _ q).mp ok⟩)

/-- One extra binary test suffices on this two-candidate slice. -/
theorem depth_with_up (b : V) :
    onCircle b ∧ b 2=1 ∧ 0<b 1 ↔ b=blueOut := by
  rw [← and_assoc,depth_one]
  constructor
  · rintro ⟨h|rfl,up⟩
    · exact h
    norm_num [other] at up
  rintro rfl
  exact ⟨.inl rfl,by norm_num [blueOut]⟩


end CollisionRing
