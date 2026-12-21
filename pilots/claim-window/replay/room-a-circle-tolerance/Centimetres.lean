import ChordInterval

noncomputable section
namespace WindowBridge.RoomA.Band
open CollisionRing
open Budget

theorem at_three : chordPoint 3 = nextPoint := by
  ext i
  fin_cases i <;> norm_num [chordPoint,nextPoint]

theorem weights : left 3 = 5/18 ∧ right 3 = -16/9 ∧ source 3 = 5/2 := by
  norm_num [left,right,source]

theorem width_three (η ε : ℝ) : width 3 η ε = (37/18)*η + (5/2)*ε := by
  rw [width, weights.1, weights.2.1, weights.2.2]
  norm_num

/-- Only this one relation is needed to preserve the signed value
    at the named target. It is not a replacement for circle agreement. -/
theorem five_halves_iff {u : V → ℝ} (q : QuadraticOn planeSet u) :
    u nextPoint = (5/2)*u testPoint ↔ 5*u blueOut = 32*u other := by
  have h := interpolation q 3
  rw [at_three,weights.1,weights.2.1,weights.2.2] at h
  constructor <;> intro e <;> linarith

theorem less_than_exact_ring :
    ∃ u, QuadraticOn planeSet u ∧ u blueOut ≠ 0 ∧ u other ≠ 0 ∧
      u testPoint = 2 ∧ u nextPoint = 5 := by
  let u := extend 32 5 2
  have shape : QuadraticOn planeSet u := extend_quadratic _ _ _
  obtain ⟨a,b,s⟩ := reads 32 5 2
  have h : u nextPoint = 5/2*u testPoint :=
    (five_halves_iff shape).mpr (by unfold u; rw [a,b]; norm_num)
  refine ⟨u, shape, ?_, ?_, s, ?_⟩
  · unfold u; rw [a]; norm_num
  · unfold u; rw [b]; norm_num
  · rw [h]; unfold u; rw [s]; norm_num

theorem target_range {η ε : ℝ} (hη : 0 ≤ η) (hε : 0 ≤ ε) (m y : ℝ) :
    (∃ u, Fits u η m ε ∧ u nextPoint = y) ↔
    |y-(5/2)*m| ≤ (37/18)*η + (5/2)*ε := by
  have h := reachable hη hε 3 m y
  rwa [at_three,weights.2.2,width_three] at h

theorem target_price {η ε : ℝ} (hη : 0 ≤ η) (hε : 0 ≤ ε) (m δ : ℝ) :
    (∀ u, Fits u η m ε → |u nextPoint| ≤ δ) ↔
    |(5/2)*m| + ((37/18)*η + (5/2)*ε) ≤ δ := by
  have h := guarantee hη hε 3 m δ
  rwa [at_three,weights.2.2,width_three] at h

/-- Keep the exact source allowance fixed at one centimetre and change
    only the assumption about the entire circle. All numbers are metres. -/
def demoError : V → ℝ := extend (1/100) (-1/100) (1/100)
def proposed (v : V) := lastX v + demoError v

theorem witness :
    Fits demoError (1/100) 0 (1/100) ∧
    demoError blueOut = 1/100 ∧ demoError other = -1/100 ∧
    demoError testPoint = 1/100 ∧ demoError nextPoint = 41/900 ∧
    proposed nextPoint = 1391/900 ∧ 4/100 < |demoError nextPoint| := by
  refine ⟨extend_fits (by norm_num) (by norm_num) (by norm_num), ?_⟩
  norm_num [demoError, extend, T, X, Y, rate, testPoint, nextPoint, proposed,
    lastX, blueOut, other]

theorem decision_changes :
    (∀ u, Fits u 0 0 (1/100) → |u nextPoint| ≤ 4/100) ∧
    ¬ (∀ u, Fits u (1/100) 0 (1/100) → |u nextPoint| ≤ 4/100) ∧
    (∃ u, Fits u (1/100) 0 (1/100) ∧ u nextPoint = 0) := by
  refine ⟨(target_price le_rfl (by norm_num) _ _).mpr (by norm_num),?_,?_⟩
  · exact fun h => (not_le.mpr witness.2.2.2.2.2.2) (h demoError witness.1)
  · exact (target_range (by norm_num) (by norm_num) _ _).mpr (by norm_num)

/-- Largest uniform circle allowance compatible with this particular
    four-centimetre guarantee when the source band is fixed. -/
theorem threshold (η : ℝ) (hη : 0 ≤ η) :
    (∀ u, Fits u η 0 (1/100) → |u nextPoint| ≤ 4/100) ↔ η ≤ 27/3700 := by
  rw [target_price hη (by norm_num)]
  norm_num
  constructor <;> intro h <;> linarith

/-- Even the weaker requirement of reproducing the first PAL caller
    at Blue rejects this deliberately inexact example. -/
theorem original_excludes_example :
    ¬ (∀ v, onCircle v → dist v blueOut ^ 2 = 9*(proposed v-1)) := by
  intro h
  have bad := h _ Budget.marks.1
  rw [proposed,witness.2.1] at bad
  norm_num [lastX,blueOut] at bad

end WindowBridge.RoomA.Band
