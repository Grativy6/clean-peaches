import ProbeLimits

/- A small, auditable repair. The degree bound need hold only on
   the plane. The old circle agreement must still be exact. -/
noncomputable section
namespace WindowBridge.RoomB.Receipt
open CollisionRing RoomA RoomA.Budget

def err (g : V → ℝ) (v : V) := g v - lastX v
def valid (g : V → ℝ) :=
  QuadraticOn planeSet (err g) ∧ Set.EqOn g lastX ringSet

theorem at_test : D testPoint = -2 := by
  rw [D,RoomA.separator.2.2,RoomA.separator.2.1]
  norm_num

/-- A single known discrepancy determines all others on the plane. -/
theorem read_plane {g : V → ℝ} (h : valid g) {v : V} (here : v ∈ planeSet) :
    err g v = (-D v/2)*err g testPoint := by
  have exactCircle : ∀ p∈ringSet, err g p=0 :=
    fun _ hp => sub_eq_zero.mpr (h.2 hp)
  obtain ⟨k,r,s,t,w,eq⟩ := classify in_plane h.1 (from_circle exactCircle)
  have zero (z : V) (l : z∈planeSet) : P z=0 := sub_eq_zero.mpr l
  rw [eq here,eq (show testPoint∈planeSet from RoomA.separator.1)]
  unfold remainder
  rw [zero v here,zero testPoint RoomA.separator.1,at_test]
  ring

def adjustment (e : ℝ) (v : V) := lastX v + remainder (-e/2) 0 0 0 0 v

theorem attains (e : ℝ) : valid (adjustment e) ∧ err (adjustment e) testPoint=e := by
  have eq : err (adjustment e) = remainder (-e/2) 0 0 0 0 := by
    funext v
    simp [err,adjustment]
  refine ⟨⟨?_,?_⟩,?_⟩
  · rw [eq]
    obtain ⟨a,b,c,d,f,g,h,i,j,k,all⟩ := remainder_quadratic (-e/2) 0 0 0 0
    exact ⟨a,b,c,d,f,g,h,i,j,k,fun v _ => all v (Set.mem_univ v)⟩
  · intro v hv
    exact sub_eq_zero.mp (show err (adjustment e) v=0 by
      rw [eq,remainder_circle _ _ _ _ _ _ hv])
  rw [eq,remainder,at_test]
  ring

/-- An exact criterion on tolerances, including the zero-error case. -/
theorem tolerance_iff {v : V} (here : v∈planeSet) {ε : ℝ} (nonneg : 0≤ε) (δ : ℝ) :
    (∀ g, valid g → |err g testPoint|≤ε → |err g v|≤δ) ↔
      |-D v/2| * ε ≤ δ := by
  constructor
  · intro all
    obtain ⟨h,t⟩ := attains ε
    have test := all _ h (by rw [t,abs_of_nonneg nonneg])
    rwa [read_plane h here,t,abs_mul,abs_of_nonneg nonneg] at test
  intro lim g h v0
  rw [read_plane h here,abs_mul]
  exact (mul_le_mul_of_nonneg_left v0 (abs_nonneg _)).trans lim

theorem five_halves {g : V → ℝ} (h : valid g) :
    err g nextPoint = (5/2)*err g testPoint := by
  have d : D nextPoint= -5 := by norm_num [D, CircleOnly, lastX, nextPoint]
  rw [read_plane h (show nextPoint∈planeSet from cubic_facts.2.2.1),d]
  norm_num

theorem price_at_next {ε : ℝ} (nonneg : 0≤ε) (δ : ℝ) :
    (∀ g, valid g → |err g testPoint|≤ε → |err g nextPoint|≤δ) ↔ (5/2)*ε ≤ δ := by
  have d : D nextPoint= -5 := by norm_num [D,CircleOnly,lastX,nextPoint]
  rw [tolerance_iff (show nextPoint∈planeSet from cubic_facts.2.2.1) nonneg,d]
  norm_num

theorem degree_needed :
    let g := fun v => lastX v + cubic v
    Set.EqOn g lastX ringSet ∧ FiveExtra (err g) ∧
      err g testPoint=0 ∧ err g nextPoint=5 ∧ ¬ valid g := by
  let g := fun v => lastX v + cubic v
  have eq : err g=cubic := by funext v;simp [err,g]
  have extras : FiveExtra (err g) := by rw [eq];exact cubic_facts.2.1
  have gap : err g nextPoint=5 := by rw [eq];exact cubic_facts.2.2.2.2
  refine ⟨?_,extras,extras.1,gap,?_⟩
  · intro v hv
    have z : cubic v=0 := by simpa only [one_smul] using cubic_facts.1 v hv 1
    exact sub_eq_zero.mp (show err g v=0 by rw [eq,z])
  intro h
  have e := five_halves (g:=g) h
  rw [extras.1,gap] at e
  norm_num at e

end WindowBridge.RoomB.Receipt
