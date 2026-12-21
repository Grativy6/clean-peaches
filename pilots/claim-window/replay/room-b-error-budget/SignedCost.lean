import Cheapest

/- Replace a signed coefficient by a nonnegative pair. The new price
   is linear. Opposing contributions can always be cancelled. -/
noncomputable section
namespace ClaimWindow.Budget
open Module Finset

variable {I W : Type*} [Fintype I] [AddCommGroup W] [Module ℝ W]

def net (I : Type*) : (Bool × I → ℝ) →ₗ[ℝ] (I → ℝ) where
  toFun b i := b (true,i)-b (false,i)
  map_add' b d := by ext i; simp only [Pi.add_apply]; ring
  map_smul' c b := by ext i; simp only [Pi.smul_apply, smul_eq_mul, RingHom.id_apply]; ring

def fee (m ε : I → ℝ) : (Bool × I → ℝ) →ₗ[ℝ] ℝ where
  toFun b := ∑ i, ((b (true,i)-b (false,i))*m i + (b (true,i)+b (false,i))*ε i)
  map_add' b d := by
    rw [← sum_add_distrib]
    exact sum_congr rfl fun i _ => by simp only [Pi.add_apply]; ring
  map_smul' c b := by
    simp only [Pi.smul_apply, RingHom.id_apply, smul_eq_mul, mul_sum]
    exact sum_congr rfl fun _ _ => by ring

def parts (a : I → ℝ) (q : Bool × I) := if q.1 then max (a q.2) 0 else max (-a q.2) 0

omit [Fintype I] in
theorem nonnegative (a : I → ℝ) (q : Bool × I) : 0 ≤ parts a q := by
  unfold parts
  split <;> exact le_max_right _ _

omit [Fintype I] in
theorem clean (a : I → ℝ) : net I (parts a)=a := by
  ext i
  change max (a i) 0 - max (-a i) 0 = a i
  rcases le_total (a i) 0 with l|l
  · rw [max_eq_right l,max_eq_left (neg_nonneg.mpr l),zero_sub,neg_neg]
  rw [max_eq_left l,max_eq_right (neg_nonpos.mpr l),sub_zero]

theorem exact_fee (m ε a : I → ℝ) : fee m ε (parts a) = upper m ε a := by
  simp only [fee, LinearMap.coe_mk, AddHom.coe_mk, upper, read, cost, ← sum_add_distrib]
  refine sum_congr rfl fun i _ => ?_
  simp only [parts,ite_true,Bool.false_eq_true,ite_false]
  rcases le_total (a i) 0 with l|l
  · rw [max_eq_right l,max_eq_left (neg_nonneg.mpr l),abs_of_nonpos l]
    ring
  rw [max_eq_left l,max_eq_right (neg_nonpos.mpr l),abs_of_nonneg l]
  ring

theorem cancel (m ε : I → ℝ) (e : ∀ i, 0≤ε i) (b : Bool × I → ℝ) (h : ∀ q, 0≤b q) :
    upper m ε (net I b) ≤ fee m ε b := by
  simp only [upper,read,cost,net,fee,LinearMap.coe_mk,AddHom.coe_mk,← sum_add_distrib]
  apply sum_le_sum
  intro i _
  apply add_le_add le_rfl
  apply mul_le_mul_of_nonneg_right _ (e i)
  exact abs_le.mpr ⟨by linarith only [h (true,i)],by linarith only [h (false,i)]⟩

variable {r : I → W} {m ε : I → ℝ} {L : W →ₗ[ℝ] ℝ} {t : W}

theorem minimum (ok : fits r m ε L) (inSpan : t ∈ Submodule.span ℝ (Set.range r)) :
    ∃ a : I → ℝ, combine r a=t ∧ ∀ b, combine r b=t → upper m ε a ≤ upper m ε b := by
  let A := (combine r).comp (net I)
  have base : Cheapest.floor A (fee m ε) := by
    intro d pos zero
    have h := bound ok (net I d)
    change combine r (net I d)=0 at zero
    rw [zero,map_zero] at h
    exact h.trans (cancel m ε (sizes ok) d pos)
  obtain ⟨c,hc⟩ := (member_iff _ _).mp inSpan
  have works (a : I → ℝ) (h : combine r a=t) : Cheapest.ok A t (parts a) :=
    ⟨nonnegative _,by rw [show A (parts a)=combine r (net I (parts a)) by rfl,clean,h]⟩
  obtain ⟨z,h,least⟩ := Cheapest.minimum base (parts c) (works c hc)
  exact ⟨net I z,h.2,fun b e => (cancel m ε (sizes ok) _ h.1).trans
    ((least _ (works b e)).trans_eq (exact_fee m ε b))⟩

end ClaimWindow.Budget
