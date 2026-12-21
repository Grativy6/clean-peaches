import CircleOnly
import Mathlib.Algebra.Polynomial.Roots

/- Independent check of the sampling cost for one PAL circle.
   Use the proof-free PAL templates. No answers or formula parser imported. -/
noncomputable section
namespace WindowBridge.RoomA.Degree
open CollisionRing
open Polynomial hiding C
open scoped ComplexConjugate

/-- The elementary rules needed to justify a total degree upper bound.
    Affine forms use the three ambient coordinates. -/
inductive AtMost : ℕ → (V → ℝ) → Prop
  | constant (k : ℝ) : AtMost 0 (fun _ => k)
  | affine {f : V → ℝ} (a b c e : ℝ)
      (eq : ∀ v, f v = a*v 0 + b*v 1 + c*v 2 + e) : AtMost 1 f
  | add {m : ℕ} {f g : V → ℝ} (hf : AtMost m f) (hg : AtMost m g) :
      AtMost m (fun v => f v + g v)
  | mul {m n : ℕ} {f g : V → ℝ} (hf : AtMost m f) (hg : AtMost n g) :
      AtMost (m+n) (fun v => f v * g v)
  | raise {m : ℕ} {f : V → ℝ} (hf : AtMost m f) : AtMost (m+1) f

/-- Coordinates from the saved PAL request, with no omitted point. -/
def z (v : V) : ℂ := ⟨firstCoordinate v, secondCoordinate v⟩

theorem point_z (s t : ℝ) : z (point s t) = (⟨s,t⟩ : ℂ) := by
  apply Complex.ext <;> norm_num [z, secondCoordinate, firstCoordinate, point] <;> ring

theorem restore (v : V) (hv : onCircle v) : point (z v).re (z v).im = v := by
  have hp := (plane_iff v).mpr hv.1
  unfold InPlane at hp
  ext i
  fin_cases i <;> norm_num [z, secondCoordinate, firstCoordinate, point] <;> linarith

theorem point_iff (s t : ℝ) : onCircle (point s t) ↔ s^2 + t^2 = 1 := by
  have hp : InPlane (point s t) := by norm_num [point, InPlane]; ring
  rw [← exact_on_plane _ hp]
  norm_num [point, CircleOnly, lastX]
  constructor <;> intro h <;> linarith

theorem faithful : Set.InjOn z {v | onCircle v} := by
  intro v hv w hw h
  exact (restore v hv).symm.trans (by rw [h, restore w hw])

theorem unit (v : V) (hv : onCircle v) : z v * conj (z v) = 1 := by
  have h := (point_iff (z v).re (z v).im).mp (by rwa [restore v hv])
  rw [Complex.mul_conj, Complex.normSq_apply, ← sq, ← sq, h, Complex.ofReal_one]

theorem nz (v : V) (hv : onCircle v) : z v ≠ 0 := by
  intro h
  have u := unit v hv
  rw [h,zero_mul] at u
  exact zero_ne_one u

/-- A nonzero multiplier converts the restriction to one complex polynomial. -/
def Trace (d : ℕ) (f : V → ℝ) : Prop :=
  ∃ p : Polynomial ℂ, p.natDegree ≤ 2*d ∧
    ∀ v, onCircle v → p.eval (z v) = z v ^ d * (f v : ℂ)

theorem affine_trace {f : V → ℝ} (a b c e : ℝ)
    (eq : ∀ v, f v = a*v 0 + b*v 1 + c*v 2 + e) : Trace 1 f := by
  let r := -5*a/4 + b + c/2
  let s := -3*b/4 + 3*c/2
  let t := 13*a/4 + b + c/2 + e
  have pull (v : V) (hv : onCircle v) :
      f v = r*(z v).re + s*(z v).im + t := by
    rw [← restore v hv, eq, point_z]
    norm_num [point, r, s, t]
    ring
  let A : ℂ := ⟨r/2,-s/2⟩
  let B : ℂ := ⟨r/2,s/2⟩
  refine ⟨Polynomial.C A * X^2 + Polynomial.C (t : ℂ) * X + Polynomial.C B, ?_, ?_⟩
  · refine le_trans (natDegree_add_le _ _) ?_
    refine max_le (le_trans (natDegree_add_le _ _) (max_le ?_ ?_)) ?_
    · exact (natDegree_C_mul_le _ _).trans (by simp)
    · exact (natDegree_C_mul_le _ _).trans (by simp)
    · simp
  intro v hv
  have repr : (f v : ℂ) = A*z v + B*conj (z v) + (t : ℂ) := by
    apply Complex.ext <;> simp [pull v hv, A, B] <;> ring
  simp only [eval_add, eval_mul, eval_C, eval_pow, eval_X, pow_one, repr]
  calc
    _ = A*z v^2 + (t : ℂ)*z v + B*(z v*conj (z v)) := by rw [unit v hv, mul_one]
    _ = _ := by ring

theorem trace {d : ℕ} {f : V → ℝ} (h : AtMost d f) : Trace d f := by
  induction h with
  | constant k => exact ⟨Polynomial.C (k : ℂ), by simp, fun _ _ => by simp⟩
  | affine a b c e eq => exact affine_trace a b c e eq
  | add _ _ ih₁ ih₂ =>
    obtain ⟨p,hp,ep⟩ := ih₁
    obtain ⟨q,hq,eq⟩ := ih₂
    exact ⟨p+q, le_trans (natDegree_add_le _ _) (max_le hp hq),
      fun v hv => by rw [eval_add, ep v hv, eq v hv, Complex.ofReal_add, mul_add]⟩
  | mul _ _ ih₁ ih₂ =>
    obtain ⟨p,hp,ep⟩ := ih₁
    obtain ⟨q,hq,eq⟩ := ih₂
    refine ⟨p*q, le_trans natDegree_mul_le (by omega), ?_⟩
    intro v hv
    rw [eval_mul, ep v hv, eq v hv, Complex.ofReal_mul, pow_add]
    ring
  | raise _ ih =>
    obtain ⟨p,hp,ep⟩ := ih
    refine ⟨p*X, le_trans natDegree_mul_le (by rw [natDegree_X]; omega), ?_⟩
    intro v hv
    rw [eval_mul, ep v hv, eval_X, pow_succ]
    ring

/-- Any 2d+1 distinct marks suffice, including the point missed by a
    one-chart rational parametrization. The degree proof concerns the error. -/
theorem enough {d n : ℕ} {f : V → ℝ} (bound : AtMost d f) (many : 2*d < n)
    (p : Fin n → V) (inside : ∀ i, onCircle (p i)) (unique : Function.Injective p) :
    (∀ i, f (p i) = 0) ↔ ∀ v, onCircle v → f v = 0 := by
  refine ⟨fun zero => ?_, fun h i => h _ (inside i)⟩
  obtain ⟨q,hq,ev⟩ := trace bound
  have inj : Function.Injective (fun i => z (p i)) :=
    fun i j e => unique (faithful (inside i) (inside j) e)
  have vanishes : q = 0 := by
    apply Polynomial.eq_zero_of_natDegree_lt_card_of_eval_eq_zero q inj
    · intro i
      rw [ev _ (inside i), zero i, Complex.ofReal_zero, mul_zero]
    · rw [Fintype.card_fin]
      exact lt_of_le_of_lt hq many
  intro v hv
  have e := ev v hv
  rw [vanishes, eval_zero] at e
  exact Complex.ofReal_eq_zero.mp ((mul_eq_zero.mp e.symm).resolve_left (pow_ne_zero d (nz v hv)))

end WindowBridge.RoomA.Degree
