import CircleOnly

/- Conditional inspection costs for exact equality. Apply these statements to
   the discrepancy (returned value minus requested value), never to a label.
   No degree bound is inferred from finitely many observations. -/
noncomputable section
namespace WindowBridge.RoomA.Budget
open CollisionRing

def ringSet : Set V := {v | onCircle v}
def planeSet : Set V := {v | InPlane v}
def D (v : V) : ℝ := CircleOnly v - lastX v
def P (v : V) : ℝ := 2*v 0 + 2*v 1 + v 2 - 9

/-- A polynomial of total degree at most two on the claimed set.
    Values outside that set can be arbitrary. -/
def QuadraticOn (s : Set V) (u : V → ℝ) : Prop :=
  ∃ a b c d e f g h i j : ℝ, ∀ v ∈ s,
    u v = a*(v 0)^2 + b*(v 1)^2 + c*(v 2)^2 + d*v 0*v 1 + e*v 0*v 2 +
          f*v 1*v 2 + g*v 0 + h*v 1 + i*v 2 + j

def FiveOn (u : V → ℝ) : Prop :=
  u blueOut = 0 ∧ u incoming = 0 ∧ u other = 0 ∧
  u !₂[4,1,-1] = 0 ∧ u !₂[5/2,1,2] = 0

def FiveExtra (u : V → ℝ) : Prop :=
  u testPoint = 0 ∧ u 0 = 0 ∧ u !₂[1,0,0] = 0 ∧
  u !₂[0,1,0] = 0 ∧ u !₂[0,0,1] = 0

theorem marks : onCircle blueOut ∧ onCircle incoming ∧ onCircle other ∧
    onCircle !₂[4,1,-1] ∧ onCircle !₂[5/2,1,2] := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  all_goals
    apply (exact_on_plane _ (by norm_num [InPlane, blueOut, incoming, other])).mp
    norm_num [CircleOnly, lastX, blueOut, incoming, other]

theorem from_circle {u : V → ℝ} (h : ∀ v ∈ ringSet, u v = 0) : FiveOn u :=
  ⟨h _ marks.1, h _ marks.2.1, h _ marks.2.2.1,
   h _ marks.2.2.2.1, h _ marks.2.2.2.2⟩

/-- All quadratic discrepancies that the five readings miss. -/
def remainder (k r s t w : ℝ) (v : V) : ℝ :=
  k * D v + P v * (r*v 0 + s*v 1 + t*v 2 + w)

theorem remainder_quadratic (k r s t w : ℝ) :
    QuadraticOn Set.univ (remainder k r s t w) := by
  refine ⟨2*r, 2*k+2*s, 2*k+t, -2*k+2*r+2*s, -k+r+2*t, s+2*t,
    2*w-9*r, 2*w-9*s, w-9*t, -9*w, ?_⟩
  intro v _
  unfold remainder D CircleOnly lastX P
  ring

theorem remainder_circle (k r s t w : ℝ) (v : V) (hv : onCircle v) :
    remainder k r s t w v = 0 := by
  have hp := (plane_iff v).mpr hv.1
  unfold InPlane at hp
  simp [remainder, D, P, on_circle v hv, hp]

theorem classify {S : Set V} (cover : ringSet ⊆ S) {u : V → ℝ}
    (degree : QuadraticOn S u) (check : FiveOn u) :
    ∃ k r s t w : ℝ, Set.EqOn u (remainder k r s t w) S := by
  obtain ⟨a,b,c,d,e,f,g,h,i,j,q⟩ := degree
  obtain ⟨u₁,u₂,u₃,u₄,u₅⟩ := check
  rw [q _ (cover marks.1)] at u₁
  rw [q _ (cover marks.2.1)] at u₂
  rw [q _ (cover marks.2.2.1)] at u₃
  rw [q _ (cover marks.2.2.2.1)] at u₄
  rw [q _ (cover marks.2.2.2.2)] at u₅
  norm_num [blueOut, incoming, other] at u₁ u₂ u₃ u₄ u₅
  let k := (a+b-d)/4
  let r := a/2
  let s := b/2-k
  let t := c-2*k
  let w := -j/9
  have he : e = -k+r+2*t := by unfold t r k; linarith
  have hf : f = s+2*t := by unfold s t k; linarith
  have hg : g = 2*w-9*r := by unfold w r; linarith
  have hh : h = 2*w-9*s := by unfold w s k; linarith
  have hi : i = w-9*t := by unfold w t k; linarith
  refine ⟨k,r,s,t,w,?_⟩
  intro v hv
  rw [q v hv, he, hf, hg, hh, hi]
  unfold remainder P D CircleOnly lastX r s t w k
  ring

theorem five_iff_circle {u : V → ℝ} (degree : QuadraticOn ringSet u) :
    FiveOn u ↔ ∀ v ∈ ringSet, u v = 0 := by
  refine ⟨fun check => ?_, from_circle⟩
  obtain ⟨k,r,s,t,w,h⟩ := classify (Set.Subset.refl _) degree check
  exact fun v hv => (h hv).trans (remainder_circle k r s t w v hv)

theorem in_plane : ringSet ⊆ planeSet :=
  fun v hv => (plane_iff v).mpr hv.1

theorem D_zero_iff (v : V) (p : InPlane v) : D v = 0 ↔ onCircle v :=
  sub_eq_zero.trans (exact_on_plane v p)

/-- Any one further point in the plane off the circle works. -/
theorem plane_iff_extra {u : V → ℝ} (degree : QuadraticOn planeSet u)
    (check : FiveOn u) (v : V) (p : InPlane v) (off : ¬ onCircle v) :
    (∀ b ∈ planeSet, u b = 0) ↔ u v = 0 := by
  obtain ⟨k,r,s,t,w,h⟩ := classify in_plane degree check
  have radial (b : V) (hb : InPlane b) : u b = k * D b := by
    rw [h (show b ∈ planeSet from hb)]
    unfold InPlane at hb
    simp [remainder, P, hb]
  refine ⟨fun H => H v p, fun e b hb => ?_⟩
  rw [radial v p] at e
  have hk := (mul_eq_zero.mp e).resolve_right (mt (D_zero_iff v p).mp off)
  rw [radial b hb, hk, zero_mul]

theorem five_extra_zero {k r s t w : ℝ} (h : FiveExtra (remainder k r s t w)) :
    k = 0 ∧ r = 0 ∧ s = 0 ∧ t = 0 ∧ w = 0 := by
  norm_num [FiveExtra, remainder, D, CircleOnly, lastX, P, testPoint] at h
  obtain ⟨h₁,h₂,h₃,h₄,h₅⟩ := h
  exact ⟨by linarith, by linarith, by linarith, by linarith, by linarith⟩

theorem all_iff_five_extra {u : V → ℝ} (degree : QuadraticOn Set.univ u)
    (check : FiveOn u) : (∀ v, u v = 0) ↔ FiveExtra u := by
  refine ⟨fun h => ⟨h _,h _,h _,h _,h _⟩, fun e => ?_⟩
  obtain ⟨k,r,s,t,w,h⟩ := classify (Set.subset_univ _) degree check
  have same : u = remainder k r s t w := funext fun v => h (Set.mem_univ v)
  rw [same] at e ⊢
  obtain ⟨rfl,rfl,rfl,rfl,rfl⟩ := five_extra_zero e
  simp [remainder]

end WindowBridge.RoomA.Budget
