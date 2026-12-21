import QuadraticBudget

/- Exact lower bound for additional scalar readings. The adversary may
   choose a quadratic discrepancy after the list of inputs is fixed. -/
noncomputable section
namespace WindowBridge.RoomA.Budget
open CollisionRing

def errors (c : Fin 5 → ℝ) := remainder (c 0) (c 1) (c 2) (c 3) (c 4)

def readAt {n : ℕ} (p : Fin n → V) : (Fin 5 → ℝ) →ₗ[ℝ] (Fin n → ℝ) where
  toFun c j := errors c (p j)
  map_add' a b := by
    funext j
    simp only [errors, remainder, Pi.add_apply]
    ring
  map_smul' a b := by
    funext j
    simp only [errors, remainder, Pi.smul_apply, smul_eq_mul, RingHom.id_apply]
    ring

theorem identifiable (c : Fin 5 → ℝ) (h : FiveExtra (errors c)) : c = 0 := by
  obtain ⟨h₀,h₁,h₂,h₃,h₄⟩ := five_extra_zero h
  funext j
  fin_cases j <;> first | exact h₀ | exact h₁ | exact h₂ | exact h₃ | exact h₄

/-- Even allowing the monitor the entire circle for free, any four or
    fewer chosen points miss a nonzero quadratic discrepancy. -/
theorem short_list {n : ℕ} (bound : n < 5) (p : Fin n → V) :
    ∃ u : V → ℝ, QuadraticOn Set.univ u ∧
      (∀ v ∈ ringSet, u v = 0) ∧ (∀ j, u (p j) = 0) ∧ ¬ FiveExtra u := by
  have small : Module.finrank ℝ (Fin n → ℝ) < Module.finrank ℝ (Fin 5 → ℝ) := by
    simpa only [Module.finrank_pi, Fintype.card_fin] using bound
  obtain ⟨c, ker, ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot
    (LinearMap.ker_ne_bot_of_finrank_lt (f := readAt p) small)
  refine ⟨errors c, remainder_quadratic _ _ _ _ _, remainder_circle _ _ _ _ _,
    fun j => ?_, fun h => ne (identifiable c h)⟩
  exact congrFun (LinearMap.mem_ker.mp ker) j

/-- A quadratic outside the two-parameter family defeats the two probes,
    the whole plane and every slider position. -/
def tilt (v : V) := P v * (v 0 - v 1)

theorem tilt_facts :
    QuadraticOn Set.univ tilt ∧ (∀ v ∈ planeSet, tilt v = 0) ∧
    (∀ t : ℝ, tilt (t • blueOut) = 0) ∧
    tilt testPoint = 0 ∧ tilt 0 = 0 ∧ tilt !₂[1,0,0] = -7 := by
  have same : tilt = remainder 0 1 (-1) 0 0 := by
    funext v
    unfold tilt remainder
    ring
  refine ⟨same.symm ▸ remainder_quadratic 0 1 (-1) 0 0, ?_, ?_, ?_⟩
  · intro v hv
    change 2*v 0 + 2*v 1 + v 2 = 9 at hv
    simp [tilt, P, hv]
  · intro t
    norm_num [tilt, blueOut]
  · norm_num [tilt, P, testPoint]

/-- Relaxing the degree bound by one already defeats all five probes. -/
def cubic (v : V) := (1 - v 1 - v 2) * D v

def nextPoint : V := !₂[3,1,1]

theorem cubic_facts :
    (∀ v ∈ ringSet, ∀ t : ℝ, cubic (t • v) = 0) ∧
    FiveExtra cubic ∧ InPlane nextPoint ∧
    lastX nextPoint = 3/2 ∧ cubic nextPoint = 5 := by
  refine ⟨?_, ?_⟩
  · intro v hv t
    simp [cubic, D, scaled_circle v hv t]
  · norm_num [FiveExtra, cubic, D, CircleOnly, lastX, InPlane, testPoint, nextPoint]

theorem cubic_not_quadratic_on_plane : ¬ QuadraticOn planeSet cubic := by
  intro q
  have h : ∀ v ∈ ringSet, cubic v = 0 := fun v hv => by
    simpa using cubic_facts.1 v hv 1
  have zero := (plane_iff_extra q (from_circle h) testPoint separator.1 misses_circle).mpr
    cubic_facts.2.1.1 nextPoint cubic_facts.2.2.1
  rw [cubic_facts.2.2.2.2] at zero
  norm_num at zero

end WindowBridge.RoomA.Budget
