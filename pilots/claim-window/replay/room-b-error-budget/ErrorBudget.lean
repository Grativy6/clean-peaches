import SignedCost
import SupportingRow

/- The public handoff. No independence assumption. The finite list may
   be empty and may contain repeats and zero error budgets. -/
noncomputable section
namespace ClaimWindow.Budget
open Module Submodule

variable {I W : Type*} [Fintype I] [AddCommGroup W] [Module ℝ W]
variable {r : I → W} {m ε : I → ℝ} {L₀ : W →ₗ[ℝ] ℝ} {t : W}

omit [Fintype I] in
/-- If the target is outside the span, every real target value is
    consistent with exactly the same source readings, not just the
    same error bars. -/
theorem outside (r : I → W) (t : W) (miss : t ∉ span ℝ (Set.range r))
    (L₀ : W →ₗ[ℝ] ℝ) (value : ℝ) :
    ∃ L : W →ₗ[ℝ] ℝ, (∀ i, L (r i)=L₀ (r i)) ∧ L t=value := by
  let S := span ℝ (Set.range r)
  have nz : S.mkQ t ≠ 0 := fun h => miss ((Submodule.Quotient.mk_eq_zero S).mp h)
  obtain ⟨f,one⟩ := Module.Projective.exists_dual_eq_one ℝ nz
  refine ⟨L₀+(value-L₀ t) • f.comp S.mkQ, fun i => ?_,?_⟩
  · have q : S.mkQ (r i)=0 := (Submodule.Quotient.mk_eq_zero S).mpr
      (subset_span (Set.mem_range_self i))
    change L₀ (r i)+(value-L₀ t) * f (S.mkQ (r i))=_
    rw [q,map_zero,mul_zero,add_zero]
  change L₀ t+(value-L₀ t)*f (S.mkQ t)=_
  rw [one,mul_one,add_sub_cancel]

omit [Fintype I] in
theorem unlimited (ok : fits r m ε L₀) (miss : t ∉ span ℝ (Set.range r)) (y : ℝ) :
    ∃ L : W →ₗ[ℝ] ℝ, fits r m ε L ∧ L t=y := by
  obtain ⟨L,eq,v⟩ := outside r t miss L₀ y
  exact ⟨L,fun i => by rw [eq i];exact ok i,v⟩

/-- A short, checkable certificate of exact optimality. A combination
    gives the upper estimate and an admissible signal attains it. -/
theorem sharp (ok : fits r m ε L₀) (inside : t ∈ span ℝ (Set.range r)) :
    ∃ (a : I → ℝ) (L : W →ₗ[ℝ] ℝ), combine r a=t ∧ fits r m ε L ∧
      L t=upper m ε a ∧ (∀ b, combine r b=t → upper m ε a ≤ upper m ε b) ∧
      ∀ G, fits r m ε G → G t ≤ L t := by
  obtain ⟨a,eq,best⟩ := minimum ok inside
  obtain ⟨L,f,atL⟩ := realize ok a eq best
  refine ⟨a,L,eq,f,atL,best,fun G g => ?_⟩
  rw [atL,← eq]
  exact bound g a

theorem upper_iff (ok : fits r m ε L₀) (t : W) (δ : ℝ) :
    (∀ L, fits r m ε L → L t ≤ δ) ↔
      ∃ a, combine r a=t ∧ upper m ε a ≤ δ := by
  constructor
  · intro h
    by_cases live : t ∈ span ℝ (Set.range r)
    · obtain ⟨a,L,eq,g,v,_⟩ := sharp ok live
      exact ⟨a,eq,v.ge.trans (h L g)⟩
    obtain ⟨L,g,v⟩ := unlimited ok live (δ+1)
    have := h L g
    linarith
  rintro ⟨a,e,le⟩ L h
  rw [← e]
  exact (bound h a).trans le

def bounded (r : I → W) (ε : I → ℝ) (L : W →ₗ[ℝ] ℝ) :=
  ∀ i, |L (r i)| ≤ ε i

omit [Fintype I] in
theorem centered (r : I → W) (ε : I → ℝ) (L : W →ₗ[ℝ] ℝ) :
    fits r 0 ε L ↔ bounded r ε L := by simp [fits,bounded]

omit [Fintype I] in
theorem zero_ok (r : I → W) (nonneg : ∀ i, 0≤ε i) : fits r 0 ε 0 :=
  fun i => by simpa using nonneg i

theorem symmetric (a : I → ℝ) : upper 0 ε a=cost ε a := by simp [upper,read]

theorem estimate (ok : bounded r ε L₀) (a : I → ℝ) (eq : combine r a=t) :
    |L₀ t| ≤ cost ε a := by
  simpa [read] using transport ((centered _ _ _).mpr ok) a eq

/-- Exact cost of transporting bounded errors to one requested row.
    The guarantee ranges over every admissible real linear error. -/
theorem error_iff (r : I → W) (ε : I → ℝ) (nonneg : ∀ i, 0≤ε i) (t : W) (δ : ℝ) :
    (∀ L, bounded r ε L → |L t| ≤ δ) ↔
      ∃ a, combine r a=t ∧ cost ε a ≤ δ := by
  constructor
  · intro all
    obtain ⟨a,h,k⟩ := (upper_iff (zero_ok r nonneg) t δ).mp
      (fun L ok => (le_abs_self _).trans (all L ((centered _ _ _).mp ok)))
    exact ⟨a,h,by rwa [symmetric] at k⟩
  rintro ⟨a,h,k⟩ L g
  exact (estimate g a h).trans k

theorem exact_cost (r : I → W) (ε : I → ℝ) (nonneg : ∀ i, 0≤ε i)
    (inside : t ∈ span ℝ (Set.range r)) :
    ∃ (a : I → ℝ) (L : W →ₗ[ℝ] ℝ), combine r a=t ∧ bounded r ε L ∧ L t=cost ε a ∧
      (∀ b, combine r b=t → cost ε a ≤ cost ε b) ∧
      (∀ G, bounded r ε G → |G t| ≤ cost ε a) := by
  obtain ⟨a,L,eq,g,e,best,_⟩ := sharp (zero_ok r nonneg) inside
  rw [symmetric] at e
  refine ⟨a,L,eq,(centered _ _ _).mp g,e,fun b h => ?_,fun _ v => estimate v a eq⟩
  simpa only [symmetric] using best b h

theorem finite_iff (r : I → W) (ε : I → ℝ) (nonneg : ∀ i, 0≤ε i) (t : W) :
    (∃ δ : ℝ, ∀ L, bounded r ε L → |L t| ≤ δ) ↔ t ∈ span ℝ (Set.range r) := by
  constructor
  · rintro ⟨δ,h⟩
    obtain ⟨a,eq,_⟩ := (error_iff r ε nonneg t δ).mp h
    exact (member_iff _ _).mpr ⟨a,eq⟩
  intro inside
  obtain ⟨a,h⟩ := (member_iff _ _).mp inside
  exact ⟨cost ε a,fun _ v => estimate v a h⟩

end ClaimWindow.Budget
