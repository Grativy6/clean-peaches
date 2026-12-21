import ReadingBounds

/- A best upper estimate is attained by a compatible linear signal.
   First define a functional on all coefficient vectors whose row
   combination belongs to the target line. Extend under the sublinear
   price, then descend to actual rows. -/
noncomputable section
namespace ClaimWindow.Budget
open Module Submodule

variable {I W E : Type*} [Fintype I] [AddCommGroup W] [Module ℝ W]
    [AddCommGroup E] [Module ℝ E]

theorem factor (A : E →ₗ[ℝ] W) (M : E →ₗ[ℝ] ℝ)
    (h : LinearMap.ker A ≤ LinearMap.ker M) :
    ∃ L : W →ₗ[ℝ] ℝ, ∀ z, L (A z)=M z := by
  let H := ((LinearMap.ker A).liftQ M h).comp A.quotKerEquivRange.symm.toLinearMap
  obtain ⟨L,eq⟩ := H.exists_extend
  refine ⟨L,fun z => ?_⟩
  have t := LinearMap.congr_fun eq (A.quotKerEquivRange (Submodule.Quotient.mk z))
  rw [LinearMap.comp_apply,Submodule.subtype_apply,LinearMap.quotKerEquivRange_apply_mk] at t
  rw [t]
  unfold H
  rw [LinearMap.comp_apply,LinearEquiv.coe_coe,LinearEquiv.symm_apply_apply]
  rfl

variable {r : I → W} {m ε : I → ℝ} {L₀ : W →ₗ[ℝ] ℝ} {t : W}

/-- For a negative multiple use an already feasible signal. This also
    prevents a contradictory set of intervals from pricing a reading. -/
theorem line_bound (ok : fits r m ε L₀) (a : I → ℝ) (eq : combine r a=t)
    (best : ∀ b, combine r b=t → upper m ε a ≤ upper m ε b)
    (x : I → ℝ) (c : ℝ) (on : c • t=combine r x) :
    c * upper m ε a ≤ upper m ε x := by
  rcases le_or_gt c 0 with h|h
  · have small := bound ok a
    rw [eq] at small
    have high := bound ok x
    rw [← on,map_smul,smul_eq_mul] at high
    exact (mul_le_mul_of_nonpos_left small h).trans high
  have u : combine r (c⁻¹ • x)=t := by
    rw [map_smul,← on,inv_smul_smul₀ h.ne']
  have cmp := best _ u
  rw [hom m ε c⁻¹ (inv_pos.mpr h)] at cmp
  exact (le_inv_mul_iff₀ h).mp cmp

theorem realize (ok : fits r m ε L₀) (a : I → ℝ) (eq : combine r a=t)
    (best : ∀ b, combine r b=t → upper m ε a ≤ upper m ε b) :
    ∃ L : W →ₗ[ℝ] ℝ, fits r m ε L ∧ L t=upper m ε a := by
  by_cases z : t=0
  · refine ⟨L₀,ok,le_antisymm (by rw [← eq];exact bound ok a) ?_⟩
    have use := best 0 (by rw [z,map_zero])
    simpa [z,upper,read,cost] using use
  obtain ⟨u,hit⟩ := Module.Projective.exists_dual_eq_one ℝ z
  let S := (span ℝ ({t} : Set W)).comap (combine r)
  let start : (I → ℝ) →ₗ[ℝ] ℝ := (upper m ε a) • (u.comp (combine r))
  have dom : ∀ x : S, start x ≤ upper m ε x := by
    intro x
    obtain ⟨c,h⟩ := mem_span_singleton.mp (show combine r x ∈ span ℝ ({t} : Set W) from x.property)
    have le := line_bound ok a eq best x c h
    change upper m ε a * u (combine r x) ≤ _
    rw [← h,map_smul,hit,smul_eq_mul,mul_one,mul_comm]
    exact le
  obtain ⟨M,keep,control⟩ :=
    exists_extension_of_le_sublinear (start.toPMap S) (upper m ε) (hom m ε)
      (subadd m ε (sizes ok)) dom
  have fixed (x : I → ℝ) (hx : x∈S) : M x=start x := keep ⟨x,hx⟩
  have ker : LinearMap.ker (combine r) ≤ LinearMap.ker M := by
    intro x h
    have zero := LinearMap.mem_ker.mp h
    have hx : x∈S := by
      change combine r x ∈ span ℝ ({t} : Set W)
      rw [zero];exact Submodule.zero_mem _
    rw [LinearMap.mem_ker,fixed x hx]
    change upper m ε a * u (combine r x) = 0
    rw [zero,map_zero,mul_zero]
  obtain ⟨L,f⟩ := factor (combine r) M ker
  refine ⟨L,fits_of_le (fun b => (f b).trans_le (control b)),?_⟩
  have here : a∈S := by
    change combine r a ∈ span ℝ ({t} : Set W)
    rw [eq]
    exact subset_span (Set.mem_singleton _)
  rw [← eq,f a,fixed a here]
  change upper m ε a * u (combine r a) = _
  rw [eq,hit,mul_one]

end ClaimWindow.Budget
