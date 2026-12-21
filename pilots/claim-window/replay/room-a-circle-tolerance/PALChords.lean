import CircleBand

/- Work in the actual PAL plane. A fixed second coordinate a means
   depth (a+1)/2. The two endpoints have first coordinates ±b. -/
noncomputable section
namespace WindowBridge.RoomA.Band
open CollisionRing Budget

def atXY (s t : ℝ) : V := !₂[(26-3*s-t)/8,(8+3*s-t)/8,(t+1)/2]

theorem on_plane (s t : ℝ) : InPlane (atXY s t) := by
  norm_num [InPlane,atXY]
  ring

theorem axes (s t : ℝ) : X (atXY s t) = s ∧ Y (atXY s t) = t := by
  norm_num [X,Y,atXY]
  constructor <;> ring

theorem back {v : V} (h : InPlane v) : atXY (X v) (Y v) = v := by
  unfold InPlane at h
  ext j
  fin_cases j <;> norm_num [atXY,X,Y] <;> linarith

theorem on_ring_iff (s t : ℝ) :
    onCircle (atXY s t) ↔ s^2 + t^2 = 10 := by
  rw [← exact_on_plane _ (on_plane s t)]
  norm_num [CircleOnly,lastX,atXY]
  constructor <;> intro h <;> linarith

def Uniform (u : V → ℝ) (η : ℝ) :=
  QuadraticOn planeSet u ∧ ∀ v, onCircle v → |u v| ≤ η

def Ends (u : V → ℝ) (a b η : ℝ) :=
  QuadraticOn planeSet u ∧ |u (atXY b a)| ≤ η ∧ |u (atXY (-b) a)| ≤ η

/-- All real positions on the chord's line must match simultaneously. -/
def Extends (a b η : ℝ) :=
  ∀ u, Ends u a b η → ∃ f, Uniform f η ∧ ∀ x, f (atXY x a) = u (atXY x a)

theorem restrict_ends {u : V → ℝ} {a b η : ℝ} (circle : a^2+b^2=10)
    (h : Uniform u η) : Ends u a b η :=
  ⟨h.1,h.2 _ ((on_ring_iff _ _).mpr (by linarith)),
    h.2 _ ((on_ring_iff _ _).mpr (by nlinarith))⟩

/-- A quadratic on the plane is a quadratic on each line. Its odd
    coefficient is affine in the line's second coordinate. -/
theorem coefficients {u : V → ℝ} (hu : QuadraticOn planeSet u) :
    ∃ k l m : ℝ, ∀ x y, u (atXY x y) =
      k*x^2 + (l + m*y)*x + u (atXY 0 y) := by
  obtain ⟨a,b,c,d,e,f,g,h,i,j,H⟩ := hu
  refine ⟨9*(a+b-d)/64,(-156*a+48*b+54*d-12*e+12*f-24*g+24*h)/64,
    (6*a-6*b-12*e+12*f)/64,?_⟩
  intro x y
  rw [H _ (on_plane _ _),H _ (on_plane _ _)]
  norm_num [atXY]
  ring

def patch (k d g c : ℝ) (v : V) : ℝ :=
  k*((X v)^2 + (Y v)^2 - 10) + X v*(d*Y v+g) + c

theorem patch_degree (k d g c : ℝ) : QuadraticOn planeSet (patch k d g c) := by
  refine ⟨64*k/9, 0, 40*k/9-4*d/3, 0, 32*k/9-16*d/3, 0,
    -48*k+8*d/3-8*g/3, 0, -16*k+56*d/3-2*g/3, 72*k-9*d+9*g+c,?_⟩
  intro v _
  unfold patch X Y
  ring

/-- A sharp separator for sufficiently long chords. -/
def separatorAt (a b : ℝ) (v : V) : ℝ :=
  X v * (10-2*a^2+a*Y v)/b^3

theorem separator_identity {a b : ℝ} (circle : a^2+b^2=10)
    {v : V} (hv : onCircle v) :
    (b^3)^2 - (X v*(10-2*a^2+a*Y v))^2 =
      (Y v-a)^2*((a*Y v+b^2)^2+a^2*(10-2*a^2)) := by
  have xx : (X v)^2 = 10-(Y v)^2 := by linarith [coordinates hv]
  have bb : b^2 = 10-a^2 := by linarith
  rw [mul_pow, xx, show (b^3)^2 = (b^2)^3 by ring, bb]
  ring

theorem sep_bound {a b : ℝ} (circle : a^2+b^2=10) (wide : a^2 ≤ 5) (pos : 0 < b)
    {v : V} (hv : onCircle v) : |separatorAt a b v| ≤ 1 := by
  have h : 0 ≤ 10-2*a^2 := by linarith
  have p : 0 < b^3 := by positivity
  rw [separatorAt,abs_div,abs_of_pos p,div_le_iff₀ p,one_mul]
  apply abs_le_of_sq_le_sq _ p.le
  rw [← sub_nonneg,separator_identity circle hv]
  positivity

theorem sep_read {a b : ℝ} (circle : a^2+b^2=10) (pos : 0 < b) (x : ℝ) :
    separatorAt a b (atXY x a) = x/b := by
  rw [separatorAt,(axes x a).1,(axes x a).2,show 10-2*a^2+a*a=b^2 by linarith]
  field_simp

end WindowBridge.RoomA.Band
