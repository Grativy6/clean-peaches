import CircleBand

/- The three coefficients are the Lagrange weights at the two circle
   endpoints and the source on the line (x,4-x,1). -/
noncomputable section
namespace WindowBridge.RoomA.Band
open CollisionRing
open Budget

def left (x : ℝ) := (x-4)*(4*x-17)/18
def right (x : ℝ) := 16*(x-2)*(x-4)/9
def source (x : ℝ) := -(x-2)*(4*x-17)/2

def width (x η ε : ℝ) := (|left x| + |right x|) * η + |source x| * ε

theorem interpolation {u : V → ℝ} (q : QuadraticOn planeSet u) (x : ℝ) :
    u (chordPoint x) = left x * u blueOut + right x * u other + source x * u testPoint := by
  obtain ⟨a,b,c,d,e,f,g,h,i,j,q⟩ := q
  rw [q _ (chord_plane x),q _ (Budget.in_plane Budget.marks.1),
      q _ (Budget.in_plane Budget.marks.2.2.1),q _ separator.1]
  norm_num [left,right,source,chordPoint,blueOut,other,testPoint]
  ring

theorem upper {u : V → ℝ} {η m ε : ℝ} (fit : Fits u η m ε) (x : ℝ) :
    |u (chordPoint x) - source x*m| ≤ width x η ε := by
  have ha := fit.2.1 _ Budget.marks.1
  have hb := fit.2.1 _ Budget.marks.2.2.1
  have eq : u (chordPoint x) - source x*m =
      left x*u blueOut + right x*u other + source x*(u testPoint-m) := by
    rw [interpolation fit.1]
    ring
  rw [eq,width,add_mul]
  refine (abs_add_le _ _).trans (add_le_add ((abs_add_le _ _).trans ?_) ?_)
  · rw [abs_mul,abs_mul]
    exact add_le_add (mul_le_mul_of_nonneg_left ha (abs_nonneg _))
      (mul_le_mul_of_nonneg_left hb (abs_nonneg _))
  · rw [abs_mul]
    exact mul_le_mul_of_nonneg_left fit.2.2 (abs_nonneg _)

def polarity (w : ℝ) : ℝ := if 0 ≤ w then 1 else -1

theorem signed (w : ℝ) : w * polarity w = |w| := by
  by_cases h : 0 ≤ w
  · simp [polarity,h,abs_of_nonneg h]
  · simp [polarity,h,abs_of_neg (lt_of_not_ge h)]

theorem allowed {b t : ℝ} (hb : 0 ≤ b) (ht : |t| ≤ 1) (w : ℝ) :
    |polarity w * b * t| ≤ b := by
  have h : |polarity w| = 1 := by unfold polarity; split <;> norm_num
  rw [abs_mul,abs_mul,h,one_mul,abs_of_nonneg hb]
  simpa using mul_le_mul_of_nonneg_left ht hb

/-- The same selected function realizes the values in all its constraints. -/
theorem realize {η ε t : ℝ} (hη : 0 ≤ η) (hε : 0 ≤ ε) (ht : |t| ≤ 1) (x m : ℝ) :
    ∃ u, Fits u η m ε ∧ u (chordPoint x) = source x*m + width x η ε*t := by
  let a := polarity (left x)*η*t
  let b := polarity (right x)*η*t
  let s := m + polarity (source x)*ε*t
  have hs : |s-m| ≤ ε := by
    rw [show s-m = polarity (source x)*ε*t by unfold s; ring]
    exact allowed hε ht _
  have fit : Fits (extend a b s) η m ε := extend_fits (allowed hη ht _) (allowed hη ht _) hs
  refine ⟨_,fit,?_⟩
  obtain ⟨pa,pb,ps⟩ := reads a b s
  rw [interpolation fit.1,pa,pb,ps,width,← signed (left x),← signed (right x),← signed (source x)]
  unfold a b s
  ring

/-- Sharp range for every input on the depth-one line, including
    extrapolation beyond both endpoints and signs of either orientation. -/
theorem reachable {η ε : ℝ} (hη : 0 ≤ η) (hε : 0 ≤ ε) (x m y : ℝ) :
    (∃ u, Fits u η m ε ∧ u (chordPoint x) = y) ↔
      |y-source x*m| ≤ width x η ε := by
  constructor
  · rintro ⟨u,fit,rfl⟩
    exact upper fit x
  · intro h
    by_cases hz : width x η ε = 0
    · rw [hz] at h
      have exactValue : y = source x*m := sub_eq_zero.mp (abs_nonpos_iff.mp h)
      simpa [hz,exactValue] using realize hη hε (by norm_num : |(0:ℝ)| ≤ 1) x m
    · have pos : 0 < width x η ε :=
        lt_of_le_of_ne ((abs_nonneg _).trans h) (Ne.symm hz)
      let t := (y-source x*m)/width x η ε
      have ht : |t| ≤ 1 := by
        unfold t
        rw [abs_div,abs_of_pos pos,div_le_iff₀ pos,one_mul]
        exact h
      obtain ⟨u,fit,eq⟩ := realize hη hε ht x m
      refine ⟨u,fit,?_⟩
      rw [eq,mul_comm (width x η ε)]
      unfold t
      rw [div_mul_cancel₀ _ hz]
      ring

/-- Necessary and sufficient for every admissible signed error to be
    within the absolute tolerance at the requested point. -/
theorem guarantee {η ε : ℝ} (hη : 0 ≤ η) (hε : 0 ≤ ε) (x m δ : ℝ) :
    (∀ u, Fits u η m ε → |u (chordPoint x)| ≤ δ) ↔
    |source x*m| + width x η ε ≤ δ := by
  constructor
  · intro all
    obtain ⟨p,hp,ep⟩ := realize hη hε (by norm_num : |(1:ℝ)| ≤ 1) x m
    obtain ⟨n,hn,en⟩ := realize hη hε (by norm_num : |(-1:ℝ)| ≤ 1) x m
    have a := (abs_le.mp (all p hp)).2
    have b := (abs_le.mp (all n hn)).1
    rw [ep] at a
    rw [en] at b
    rcases le_total 0 (source x*m) with h|h
    · rw [abs_of_nonneg h]; linarith
    · rw [abs_of_nonpos h]; linarith
  · intro h u fit
    have hu := upper fit x
    obtain ⟨lo,hi⟩ := abs_le.mp hu
    apply abs_le.mpr
    constructor <;> linarith [le_abs_self (source x*m), neg_le_abs (source x*m)]

end WindowBridge.RoomA.Band
