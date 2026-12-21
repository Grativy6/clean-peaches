import LineBoundary
import PALChords

/- One claim about a point, one about the reported data, one about the
    formula family. A success on the first cannot discharge the others. -/
noncomputable section
namespace WindowBridge.Candidate
open CollisionRing RoomA RoomA.Budget RoomA.Band

def den (a b : ℝ) := 10*a^2+16*a*b+10*b^2
def ray (a b : ℝ) : V :=
  !₂[2+9*a^2/den a b, 2+9*a*b/den a b, 1-18*a*(a+b)/den a b]

theorem positive {a b : ℝ} (h : a ≠ 0 ∨ b ≠ 0) : 0 < den a b := by
  unfold den
  rcases h with h|h
  · nlinarith [sq_pos_of_ne_zero h,sq_nonneg b,sq_nonneg (a+b)]
  · nlinarith [sq_pos_of_ne_zero h,sq_nonneg a,sq_nonneg (a+b)]

theorem plane (a b : ℝ) : InPlane (ray a b) := by
  norm_num [InPlane,ray]
  ring

theorem circle (a b : ℝ) : onCircle (ray a b) := by
  apply (exact_on_plane _ (plane a b)).mp
  have e := plane a b
  unfold InPlane at e
  rw [CircleOnly,e,lastX]
  by_cases h : a ≠ 0 ∨ b ≠ 0
  · have nz := (positive h).ne'
    norm_num [ray]
    field_simp
    unfold den
    ring
  · push Not at h
    norm_num [ray,h.1,h.2,den]

theorem cover {v : V} (h : onCircle v) :
    ∃ a b, 0 ≤ a ∧ 0 ≤ b ∧ (a ≠ 0 ∨ b ≠ 0) ∧ (ray a b = v ∨ ray a (-b) = v) := by
  let a := v 0 - 2
  let b := v 1 - 2
  have p := (plane_iff v).mpr h.1
  have q := on_circle v h
  unfold InPlane at p
  have z : v 2 = 9-2*v 0-2*v 1 := by linarith
  rw [CircleOnly,p,lastX,z] at q
  have e : den a b = 9*a := by
    unfold a b den
    linarith
  by_cases nz : a ≠ 0 ∨ b ≠ 0
  · have ap : 0 < a := by linarith [positive nz]
    have eq : ray a b = v := by
      have ax : v 0 = 2+a := by unfold a; ring
      have byy : v 1 = 2+b := by unfold b; ring
      have az : v 2 = 1-2*(a+b) := by linarith
      ext i
      have ann := ap.ne'
      fin_cases i
      · norm_num [ray,e]
        rw [ax]
        field_simp
      · norm_num [ray,e]
        rw [byy]
        field_simp
      · norm_num [ray,e]
        rw [az]
        field_simp
        ring
    rcases le_total 0 b with hb|hb
    · exact ⟨a,b,ap.le,hb,Or.inl ap.ne',Or.inl eq⟩
    · exact ⟨a,-b,ap.le,neg_nonneg.mpr hb,Or.inl ap.ne',Or.inr (by rwa [neg_neg])⟩
  · push Not at nz
    have x : v 0 = 2 := sub_eq_zero.mp nz.1
    have y : v 1 = 2 := sub_eq_zero.mp nz.2
    refine ⟨0,1,le_rfl,zero_le_one,Or.inr one_ne_zero,Or.inl ?_⟩
    ext i
    fin_cases i <;> norm_num [ray,x,y,z,den]

def signs (u : V → ℝ) (η a b : ℝ) : Prop :=
  0 ≤ (den a b)^2 * (η + u (ray a b)) ∧ 0 ≤ (den a b)^2 * (η - u (ray a b))

/-- The point omitted by an affine parametrisation is included at a=0. -/
theorem band_iff (u : V → ℝ) (η : ℝ) :
    (∀ v, onCircle v → |u v| ≤ η) ↔
    ∀ a b : ℝ, 0 ≤ a → 0 ≤ b → signs u η a b ∧ signs u η a (-b) := by
  constructor
  · intro h a b _ _
    have ok (r s : ℝ) : signs u η r s := by
      obtain ⟨lo,hi⟩ := abs_le.mp (h _ (circle r s))
      exact ⟨mul_nonneg (sq_nonneg _) (by linarith),
        mul_nonneg (sq_nonneg _) (by linarith)⟩
    exact ⟨ok _ _,ok _ _⟩
  · intro h v hv
    obtain ⟨a,b,ha,hb,nz,e⟩ := cover hv
    have back (r s : ℝ) (hn : r ≠ 0 ∨ s ≠ 0) (ok : signs u η r s) :
        |u (ray r s)| ≤ η := by
      have pos := pow_pos (positive hn) 2
      have lo := nonneg_of_mul_nonneg_right ok.1 pos
      have hi := nonneg_of_mul_nonneg_right ok.2 pos
      exact abs_le.mpr ⟨by linarith,by linarith⟩
    rcases e with rfl|rfl
    · exact back _ _ nz (h a b ha hb).1
    · exact back _ _ (by simpa using nz) (h a b ha hb).2

def Good (F : ℝ → ℝ → ℝ) : Prop := ∀ a b, 0 ≤ a → 0 ≤ b → 0 ≤ F a b

/-- A closed subdivision includes both seams. -/
theorem halves (F : ℝ → ℝ → ℝ) :
    Good F ↔ Good (fun x y => F (2*x+y) y) ∧ Good (fun x y => F x (x+2*y)) := by
  constructor
  · intro h
    exact ⟨fun x y hx hy => h _ _ (by positivity) hy, fun x y hx hy => h _ _ hx (by positivity)⟩
  · rintro ⟨l,r⟩ a b ha hb
    rcases le_total b a with h|h
    · simpa only [show 2*((a-b)/2)+b=a by ring] using l ((a-b)/2) b (by linarith) hb
    · simpa only [show a+2*((b-a)/2)=b by ring] using r a ((b-a)/2) ha (by linarith)

theorem coefficients {n : ℕ} (c : Fin (n+1) → ℝ) (h : ∀ i, 0 ≤ c i) :
    Good (fun x y => ∑ i, c i * x^(n-i.val) * y^i.val) := by
  intro a b ha hb
  exact Finset.sum_nonneg (fun i _ => mul_nonneg (mul_nonneg (h i) (pow_nonneg ha _)) (pow_nonneg hb _))

theorem restore_square (F G H : ℝ → ℝ → ℝ) (n : ℕ)
    (identity : ∀ a b, F a b = a^n * (G a b)^2 * H a b) (h : Good H) : Good F := by
  intro a b ha hb
  rw [identity]
  exact mul_nonneg (mul_nonneg (pow_nonneg ha _) (sq_nonneg _)) (h a b ha hb)

/-- The original formula and a tilted replacement agree at every
    depth-one input. The latter meets the two small bands but violates the
    whole-circle assumption in the four-centimetre example. -/
def hidden (v : V) := (1-v 2)/2

theorem same_reading_wrong_family :
    LineBoundary.Endpoints hidden (1/100) 0 (1/100) ∧
    (∀ x, hidden (chordPoint x) = 0) ∧
    |hidden nextPoint| ≤ 1/25 ∧ ¬ Fits hidden (1/100) 0 (1/100) := by
  refine ⟨⟨⟨0,0,0,0,0,0,0,0,-1/2,1/2,?_⟩,?_,?_,?_⟩,?_,?_,?_⟩
  · intro v _
    unfold hidden
    ring
  · norm_num [hidden,blueOut]
  · norm_num [hidden,other]
  · norm_num [hidden,testPoint]
  · intro x
    norm_num [hidden,chordPoint]
  · norm_num [hidden,nextPoint]
  · intro h
    have e := h.2.1 _ marks.2.2.2.1
    norm_num [hidden] at e

theorem meets_family_wrong_answer :
    Fits demoError (1/100) 0 (1/100) ∧ 1/25 < |demoError nextPoint| :=
  ⟨witness.1,by norm_num [witness.2.2.2.2.1]⟩

/-- Five samples determine a quadratic on the circle at zero error.
    A finite tolerance changes the question. -/
def Five (u : V → ℝ) (η : ℝ) : Prop :=
  |u blueOut| ≤ η ∧ |u incoming| ≤ η ∧ |u other| ≤ η ∧
  |u !₂[4,1,-1]| ≤ η ∧ |u !₂[5/2,1,2]| ≤ η

def depth (k : ℝ) (v : V) : ℝ := k * (Y v)^2

theorem quadratic_depth (k : ℝ) : QuadraticOn planeSet (depth k) := by
  refine ⟨0,0,4*k,0,0,0,0,0,-4*k,k,?_⟩
  intro v _
  unfold depth Y
  ring

theorem five_price (k η : ℝ) : Five (depth k) η ↔ 9*|k| ≤ η := by
  norm_num [Five,depth,Y,blueOut,incoming,other,abs_mul]
  constructor
  · intro h
    linarith
  · intro h
    have z := abs_nonneg k
    repeat' constructor <;> linarith

theorem ring_price (k η : ℝ) :
    (∀ v, onCircle v → |depth k v| ≤ η) ↔ 10*|k| ≤ η := by
  constructor
  · intro h
    have sq : (Real.sqrt 10)^2 = 10 := Real.sq_sqrt (by norm_num)
    have ok := (on_ring_iff 0 (Real.sqrt 10)).mpr (by norm_num [sq])
    have l := h _ ok
    rw [depth,(axes _ _).2,sq,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<10)] at l
    rwa [mul_comm] at l
  · intro h v hv
    have y2 : (Y v)^2 ≤ 10 := by linarith [coordinates hv,sq_nonneg (X v)]
    rw [depth,abs_mul,abs_of_nonneg (sq_nonneg (Y v)),mul_comm]
    exact (mul_le_mul_of_nonneg_right y2 (abs_nonneg k)).trans h

theorem gap :
    Five (depth (1/900)) (1/100) ∧
    |depth (1/900) testPoint| ≤ 1/100 ∧
    |depth (1/900) nextPoint| ≤ 1/25 ∧
    ¬ (∀ v, onCircle v → |depth (1/900) v| ≤ 1/100) ∧
    (∀ v, onCircle v → |depth (1/1000) v| ≤ 1/100) := by
  rw [five_price,ring_price,ring_price]
  norm_num [depth,Y,testPoint,nextPoint]

theorem rational_witness :
    onCircle !₂[185/52,77/52,-14/13] ∧
    depth (1/900) !₂[185/52,77/52,-14/13] = 1681/152100 ∧ (1:ℝ)/100 < 1681/152100 := by
  constructor
  · apply (exact_on_plane _ (by norm_num [InPlane])).mp
    norm_num [CircleOnly,lastX]
  · norm_num [depth,Y]

end WindowBridge.Candidate
