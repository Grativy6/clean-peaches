import CircleDegree

/- An explicit lower bound. Points may repeat. The missed point can be
   prescribed anywhere else on the same PAL circle. -/
noncomputable section
namespace WindowBridge.RoomA.Degree
open CollisionRing
open scoped ComplexConjugate

theorem lift_degree {m n : ℕ} {f : V → ℝ} (h : AtMost m f) (le : m ≤ n) :
    AtMost n f := by
  induction le with
  | refl => exact h
  | step _ ih => exact .raise ih

theorem affine_coordinates {f : V → ℝ} (r s t : ℝ)
    (h : ∀ v, f v = r*(z v).re + s*(z v).im + t) : AtMost 1 f := by
  apply AtMost.affine (-4*r/5+4*s/15) 0 (2*s/3) (13*r/5-6*s/5+t)
  intro v
  rw [h]
  simp only [z, secondCoordinate, firstCoordinate]
  ring

def chord (A B : ℂ) (v : V) : ℂ := z v - (A+B) + A*B*conj (z v)

theorem chord_identity (A B : ℂ) (v : V) (hv : onCircle v) :
    z v * chord A B v = (z v-A)*(z v-B) := by
  calc
    _ = z v*(z v-(A+B)) + A*B*(z v*conj (z v)) := by unfold chord; ring
    _ = _ := by rw [unit v hv]; ring

theorem chord_zero (A B : ℂ) (v : V) (hv : onCircle v) :
    chord A B v = 0 ↔ z v = A ∨ z v = B := by
  have h : z v * chord A B v = 0 ↔ chord A B v = 0 := by
    rw [mul_eq_zero, or_iff_right (nz v hv)]
  rw [← h, chord_identity A B v hv, mul_eq_zero, sub_eq_zero, sub_eq_zero]

theorem chord_re (A B : ℂ) : AtMost 1 (fun v => (chord A B v).re) := by
  apply affine_coordinates (1 + (A*B).re) (A*B).im (-(A+B).re)
  intro v
  simp only [chord, Complex.add_re, Complex.sub_re, Complex.mul_re,
    Complex.mul_im, Complex.conj_re, Complex.conj_im]
  ring

theorem chord_im (A B : ℂ) : AtMost 1 (fun v => (chord A B v).im) := by
  apply affine_coordinates (A*B).im (1 - (A*B).re) (-(A+B).im)
  intro v
  simp only [chord, Complex.add_im, Complex.sub_im, Complex.mul_im,
    Complex.mul_re, Complex.conj_re, Complex.conj_im]
  ring

/-- Pick a real affine form vanishing at both samples but not at the
    specified third point. A repeated point also works. -/
theorem line_through {a b w : V} (ha : onCircle a) (hb : onCircle b) (hw : onCircle w)
    (wa : w ≠ a) (wb : w ≠ b) :
    ∃ l : V → ℝ, AtMost 1 l ∧ l a = 0 ∧ l b = 0 ∧ l w ≠ 0 := by
  let F := chord (z a) (z b)
  have fa : F a = 0 := (chord_zero _ _ a ha).mpr (.inl rfl)
  have fb : F b = 0 := (chord_zero _ _ b hb).mpr (.inr rfl)
  have fw : F w ≠ 0 := by
    intro e
    rcases (chord_zero _ _ w hw).mp e with x|x
    · exact wa (faithful hw ha x)
    · exact wb (faithful hw hb x)
  by_cases hr : (F w).re = 0
  · exact ⟨fun v => (F v).im, chord_im _ _, by simp [fa], by simp [fb],
      fun hi => fw (Complex.ext hr hi)⟩
  · exact ⟨fun v => (F v).re, chord_re _ _, by simp [fa], by simp [fb], hr⟩

/-- For any list of at most 2d points, a degree ≤ d polynomial can
    pass the entire list and fail at ANY specified untested circle point. -/
theorem miss_at {d n : ℕ} (p : Fin n → V) (inside : ∀ i, onCircle (p i))
    (few : n ≤ 2*d) {w : V} (hw : onCircle w) (fresh : ∀ i, w ≠ p i) :
    ∃ f : V → ℝ, AtMost d f ∧ (∀ i, f (p i) = 0) ∧ f w ≠ 0 := by
  induction d generalizing n with
  | zero =>
    have hn : n = 0 := by omega
    subst n
    exact ⟨_, AtMost.constant 1, fun i => Fin.elim0 i, one_ne_zero⟩
  | succ d ih =>
    cases n with
    | zero => exact ⟨_, lift_degree (AtMost.constant 1) (Nat.zero_le _),
        fun i => Fin.elim0 i, one_ne_zero⟩
    | succ n =>
      cases n with
      | zero =>
        obtain ⟨l,hl,ha,_,hw'⟩ := line_through (inside 0) (inside 0) hw (fresh 0) (fresh 0)
        exact ⟨_,lift_degree hl (by omega), fun i => by fin_cases i; exact ha,hw'⟩
      | succ n =>
        obtain ⟨f,hf,zero,wit⟩ := ih (fun j : Fin n => p j.succ.succ)
          (fun j => inside _) (by omega) (fun j => fresh _)
        obtain ⟨l,hl,ha,hb,hw'⟩ := line_through (inside 0) (inside 1) hw (fresh 0) (fresh 1)
        refine ⟨_, .mul hf hl, ?_, mul_ne_zero wit hw'⟩
        intro i
        refine Fin.cases ?_ (fun j => ?_) i
        · exact mul_eq_zero_of_right _ ha
        refine Fin.cases ?_ (fun k => ?_) j
        · exact mul_eq_zero_of_right _ hb
        · exact mul_eq_zero_of_left (zero k) _

theorem fresh_mark {n : ℕ} (p : Fin n → V) :
    ∃ w, onCircle w ∧ ∀ i, w ≠ p i := by
  obtain ⟨s,⟨lo,hi⟩,new⟩ := (Set.Ioo_infinite (by norm_num : (0:ℝ) < 1)).exists_notMem_finset
    (Finset.univ.image (fun i => (z (p i)).re))
  let t := Real.sqrt (1-s^2)
  refine ⟨point s t, (point_iff s t).mpr ?_, ?_⟩
  · rw [show t^2 = 1-s^2 from Real.sq_sqrt (by nlinarith)]
    ring
  · intro i h
    apply new
    exact Finset.mem_image.mpr ⟨i,Finset.mem_univ _,by rw [← h, point_z]⟩

theorem sharp {d n : ℕ} (p : Fin n → V) (inside : ∀ i, onCircle (p i))
    (unique : Function.Injective p) :
    (∀ f : V → ℝ, AtMost d f → (∀ i, f (p i) = 0) → ∀ v, onCircle v → f v = 0)
      ↔ 2*d < n := by
  constructor
  · intro valid
    by_contra! few
    obtain ⟨w,hw,fresh⟩ := fresh_mark p
    obtain ⟨f,bound,hits,apart⟩ := miss_at p inside few hw fresh
    exact apart (valid _ bound hits _ hw)
  · exact fun many _ bound => (enough bound many p inside unique).mp

end WindowBridge.RoomA.Degree
