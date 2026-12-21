import Mathlib.Basic.Real.Basic
import Mathlib.LinearAlgebra.Dual.Lemmas
import Mathlib.LinearAlgebra.Finsupp.LinearCombination
import Mathlib.Analysis.Convex.Cone.Extension
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/- A finite list of declared rows, closed error intervals and a
   single requested row in an arbitrary real vector space. -/
noncomputable section
namespace ClaimWindow.Budget
open Module Finset

variable {I W : Type*} [Fintype I] [AddCommGroup W] [Module ℝ W]

/-- Any unknown linear functional compatible with the observed intervals. -/
def fits (r : I → W) (m ε : I → ℝ) (L : W →ₗ[ℝ] ℝ) :=
  ∀ i, |L (r i) - m i| ≤ ε i

def combine (r : I → W) : (I → ℝ) →ₗ[ℝ] W where
  toFun a := ∑ i, a i • r i
  map_add' a b := by simp [add_smul,sum_add_distrib]
  map_smul' c a := by simp [smul_sum,smul_smul]

def cost (ε a : I → ℝ) : ℝ := ∑ i, |a i| * ε i
def read (m a : I → ℝ) : ℝ := ∑ i, a i * m i
def upper (m ε a : I → ℝ) : ℝ := read m a + cost ε a

theorem apply_combine (r : I → W) (a : I → ℝ) (L : W →ₗ[ℝ] ℝ) :
    L (combine r a) = ∑ i, a i * L (r i) := by
  change L (∑ i, a i • r i) = _
  rw [map_sum]
  simp only [map_smul,smul_eq_mul]

theorem hom (m ε : I → ℝ) (c : ℝ) (hc : 0<c) (a : I → ℝ) :
    upper m ε (c • a)=c * upper m ε a := by
  simp only [upper,read,cost, Pi.smul_apply, smul_eq_mul,abs_mul, abs_of_pos hc,
    mul_add, mul_sum, mul_assoc]

theorem subadd (m ε : I → ℝ) (nonneg : ∀ i, 0≤ε i) (a b : I → ℝ) :
    upper m ε (a+b)≤upper m ε a + upper m ε b := by
  have add : read m (a+b)=read m a + read m b := by
    simp only [read, Pi.add_apply,add_mul,sum_add_distrib]
  have c : cost ε (a+b) ≤ cost ε a + cost ε b := by
    rw [cost,cost,cost,← sum_add_distrib]
    exact sum_le_sum fun i _ => by
      rw [Pi.add_apply,← add_mul]
      exact mul_le_mul_of_nonneg_right (abs_add_le _ _) (nonneg i)
  unfold upper
  linarith only [c,add]

variable {r : I → W} {m ε : I → ℝ} {L : W →ₗ[ℝ] ℝ} {t : W}

omit [Fintype I] in
theorem sizes (ok : fits r m ε L) (i : I) : 0≤ε i :=
  (abs_nonneg _).trans (ok i)

/-- For one fixed signal and any certified linear reconstruction. -/
theorem transport (ok : fits r m ε L) (a : I → ℝ) (eq : combine r a=t) :
    |L t - read m a| ≤ cost ε a := by
  rw [← eq,apply_combine,read,← sum_sub_distrib,cost]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (sum_le_sum fun i _ => ?_)
  rw [← mul_sub,abs_mul]
  exact mul_le_mul_of_nonneg_left (ok i) (abs_nonneg _)

theorem bound (ok : fits r m ε L) (a : I → ℝ) :
    L (combine r a) ≤ upper m ε a := by
  have h := (le_abs_self _).trans (transport ok a rfl)
  unfold upper
  linarith only [h]

theorem member_iff (r : I → W) (t : W) :
    t ∈ Submodule.span ℝ (Set.range r) ↔ ∃ a, combine r a=t :=
  Submodule.mem_span_range_iff_exists_fun ℝ

theorem one_row [DecidableEq I] (r : I → W) (i : I) (v : ℝ) :
    combine r (Pi.single i v) = v • r i := by
  simp [combine,Pi.single_apply,ite_smul]

theorem single [DecidableEq I] (m ε : I → ℝ) (i : I) (v : ℝ) :
    upper m ε (Pi.single i v) = v*m i+|v| * ε i := by
  simp [upper,read,cost,Pi.single_apply,ite_mul,apply_ite abs]

theorem fits_of_le (h : ∀ a, L (combine r a) ≤ upper m ε a) : fits r m ε L := by
  classical
  intro i
  have u := h (Pi.single i 1)
  have l := h (Pi.single i (-1))
  rw [single,one_row,one_smul] at u
  rw [single,one_row,neg_one_smul,map_neg] at l
  norm_num at l u
  exact abs_le.mpr ⟨by linarith only [l],by linarith only [u]⟩

end ClaimWindow.Budget
