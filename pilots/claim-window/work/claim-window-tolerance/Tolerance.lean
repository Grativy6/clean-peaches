import PlaneReceipt
import ErrorBudget

/- A tolerance is a separate request. Exact circle agreement and the plane's
   degree bound are hypotheses, never consequences of the entered rows. -/
noncomputable section
namespace WindowBridge.Tolerance
open CollisionRing RoomA RoomA.Budget RoomB.Receipt
open ClaimWindow.Budget

variable {I : Type}
def rate (v : V) : ℝ := -D v / 2
def FitsAt (points : I → V) (center radius : I → ℝ) (e : ℝ) : Prop :=
  ∀ i, |rate (points i) * e - center i| ≤ radius i
def Consistent (points : I → V) (center radius : I → ℝ) (g : V → ℝ) : Prop :=
  valid g ∧ ∀ i, |err g (points i) - center i| ≤ radius i
def Reaches (points : I → V) (center radius : I → ℝ) (b : V) (y : ℝ) : Prop :=
  ∃ g, Consistent points center radius g ∧ err g b = y

variable {p : I → V} {m ε : I → ℝ} {g : V → ℝ} {b : V}

theorem at_source : rate testPoint = 1 := by
  rw [rate,at_test]
  norm_num

theorem at_target : rate nextPoint = 5/2 := by
  norm_num [rate,D,CircleOnly,lastX,nextPoint]

theorem on_ring {x : V} (h : onCircle x) : rate x = 0 := by
  rw [rate,D,on_circle x h,sub_self]
  norm_num

theorem readings (hp : ∀ i, p i ∈ planeSet) (hg : valid g) :
    Consistent p m ε g ↔ FitsAt p m ε (err g testPoint) := by
  unfold FitsAt Consistent
  simp only [read_plane hg (hp _), rate, hg, true_and]

theorem attain (hp : ∀ i, p i ∈ planeSet) {e : ℝ} (h : FitsAt p m ε e) :
    Consistent p m ε (adjustment e) := by
  obtain ⟨hg,ha⟩ := attains e
  exact (readings hp hg).mpr (by rwa [ha])

/-- Every scalar in the intersection has a single admissible formula. -/
theorem reaches_iff (hp : ∀ i, p i ∈ planeSet) (hb : b ∈ planeSet) (y : ℝ) :
    Reaches p m ε b y ↔ ∃ e, FitsAt p m ε e ∧ rate b * e = y := by
  constructor
  · rintro ⟨f,h,rfl⟩
    exact ⟨_,(readings hp h.1).mp h,(read_plane h.1 hb).symm⟩
  · rintro ⟨e,h,rfl⟩
    obtain ⟨v,a⟩ := attains e
    exact ⟨_,attain hp h,by rw [read_plane v hb,a,rate]⟩

/-- The two signs require two possible dual certificates. Rows can repeat. -/
theorem dual_bounds {W : Type} [Fintype I] [AddCommGroup W] [Module ℝ W]
    {r : I → W} {L₀ : W →ₗ[ℝ] ℝ} (h : fits r m ε L₀) (target : W) (δ : ℝ) :
    (∀ L, fits r m ε L → |L target| ≤ δ) ↔
      (∃ a, combine r a = target ∧ upper m ε a ≤ δ) ∧
      (∃ a, combine r a = -target ∧ upper m ε a ≤ δ) := by
  rw [← upper_iff h target δ, ← upper_iff h (-target) δ]
  constructor
  · intro ok
    refine ⟨fun L f => (abs_le.mp (ok L f)).2, ?_⟩
    intro L f
    rw [map_neg]
    exact neg_le.mp (abs_le.mp (ok L f)).1
  · rintro ⟨a,c⟩ L f
    have hneg := c L f
    rw [map_neg] at hneg
    exact abs_le.mpr ⟨neg_le.mpr hneg, a L f⟩

def scalar (e : ℝ) : ℝ →ₗ[ℝ] ℝ :=
  { toFun := fun x => x * e
    map_add' := fun _ _ => add_mul _ _ _
    map_smul' := by intro x y; change x*y*e=x*(y*e); ring }

theorem scalar_id (L : ℝ →ₗ[ℝ] ℝ) (x : ℝ) : L x = x * L 1 := by
  have h := L.map_smul x (1 : ℝ)
  simpa [smul_eq_mul] using h

/-- The PAL hypothesis realizes every scalar as a valid error model.
    Evidence of feasibility is required to avoid vacuity. -/
theorem plane_dual [Fintype I] (hp : ∀ i, p i ∈ planeSet) (hb : b ∈ planeSet)
    {z : ℝ} (ok : FitsAt p m ε z) (δ : ℝ) :
    (∀ f, Consistent p m ε f → |err f b| ≤ δ) ↔
      (∃ a, combine (rate ∘ p) a = rate b ∧ upper m ε a ≤ δ) ∧
      (∃ a, combine (rate ∘ p) a = -rate b ∧ upper m ε a ≤ δ) := by
  have start : fits (rate ∘ p) m ε (scalar z) := ok
  rw [← dual_bounds start]
  constructor
  · intro all L h
    have good : FitsAt p m ε (L 1) := by
      intro i
      rw [← scalar_id L]
      exact h i
    have bound := all _ (attain hp good)
    rw [read_plane (attains (L 1)).1 hb,(attains (L 1)).2] at bound
    rw [scalar_id L]
    exact bound
  · intro all f h
    rw [read_plane h.1 hb]
    exact all (scalar (err f testPoint)) ((readings hp h.1).mp h)

/-- A positive or negative slope needs the appropriate endpoint order. -/
theorem positive_band (c m ε e : ℝ) (h : 0 < c) :
    |c*e - m| ≤ ε ↔ (m-ε)/c ≤ e ∧ e ≤ (m+ε)/c := by
  rw [abs_le,div_le_iff₀ h, le_div_iff₀ h]
  constructor <;> rintro ⟨a,d⟩ <;> constructor <;> linarith

theorem negative_band (c m ε e : ℝ) (h : c < 0) :
    |c*e - m| ≤ ε ↔ (m+ε)/c ≤ e ∧ e ≤ (m-ε)/c := by
  rw [abs_le,div_le_iff_of_neg h,le_div_iff_of_neg h]
  constructor <;> rintro ⟨a,d⟩ <;> constructor <;> linarith

theorem zero_band (m ε e : ℝ) :
    |(0:ℝ)*e - m| ≤ ε ↔ |m| ≤ ε := by simp

theorem between {l u : ℝ} (left : FitsAt p m ε l) (right : FitsAt p m ε u)
    {x : ℝ} (lo : l ≤ x) (hi : x ≤ u) : FitsAt p m ε x := by
  intro i
  obtain ⟨a,b⟩ := abs_le.mp (left i)
  obtain ⟨c,d⟩ := abs_le.mp (right i)
  rw [abs_le]
  rcases le_total 0 (rate (p i)) with nonneg|nonpos
  · exact ⟨a.trans (sub_le_sub_right (mul_le_mul_of_nonneg_left lo nonneg) _),
           (sub_le_sub_right (mul_le_mul_of_nonneg_left hi nonneg) _).trans d⟩
  · exact ⟨c.trans (sub_le_sub_right (mul_le_mul_of_nonpos_left hi nonpos) _),
           (sub_le_sub_right (mul_le_mul_of_nonpos_left lo nonpos) _).trans b⟩

/-- Two matching endpoints and two active inequalities certify the full interval. -/
theorem interval_iff {l u : ℝ} (left : FitsAt p m ε l) (right : FitsAt p m ε u)
    (low : ∀ e, FitsAt p m ε e → l ≤ e) (high : ∀ e, FitsAt p m ε e → e ≤ u)
    (x : ℝ) : FitsAt p m ε x ↔ l ≤ x ∧ x ≤ u :=
  ⟨fun h => ⟨low _ h,high _ h⟩, fun h => between left right h.1 h.2⟩

theorem exact_interval (hp : ∀ i, p i ∈ planeSet) (hb : b ∈ planeSet)
    {l u : ℝ} (cert : ∀ e, FitsAt p m ε e ↔ l ≤ e ∧ e ≤ u)
    (nonempty : l ≤ u) (y : ℝ) :
    Reaches p m ε b y ↔
      min (rate b*l) (rate b*u) ≤ y ∧ y ≤ max (rate b*l) (rate b*u) := by
  rw [reaches_iff hp hb]
  simp only [cert]
  generalize rate b = c
  rcases lt_trichotomy 0 c with h|h|h
  · rw [min_eq_left (mul_le_mul_of_nonneg_left nonempty h.le),
        max_eq_right (mul_le_mul_of_nonneg_left nonempty h.le)]
    constructor
    · rintro ⟨e,⟨a,d⟩,rfl⟩
      exact ⟨mul_le_mul_of_nonneg_left a h.le,mul_le_mul_of_nonneg_left d h.le⟩
    · rintro ⟨a,d⟩
      exact ⟨y/c,⟨(le_div_iff₀ h).mpr (by rwa [mul_comm] at a),
        (div_le_iff₀ h).mpr (by rwa [mul_comm] at d)⟩,mul_div_cancel₀ _ h.ne'⟩
  · subst c
    constructor
    · rintro ⟨x,_,rfl⟩
      simp
    · rintro ⟨lo,hi⟩
      refine ⟨l,⟨le_rfl,nonempty⟩,?_⟩
      rw [zero_mul,zero_mul,min_self] at lo
      rw [zero_mul,zero_mul,max_self] at hi
      rw [zero_mul]
      exact le_antisymm lo hi
  · rw [min_eq_right (mul_le_mul_of_nonpos_left nonempty h.le),
        max_eq_left (mul_le_mul_of_nonpos_left nonempty h.le)]
    constructor
    · rintro ⟨e,⟨a,d⟩,rfl⟩
      exact ⟨mul_le_mul_of_nonpos_left d h.le,mul_le_mul_of_nonpos_left a h.le⟩
    · rintro ⟨a,d⟩
      exact ⟨y/c,⟨(le_div_iff_of_neg h).mpr (by rwa [mul_comm] at d),
        (div_le_iff_of_neg h).mpr (by rwa [mul_comm] at a)⟩,mul_div_cancel₀ _ h.ne⟩

theorem unrestricted (hp : ∀ i, p i ∈ planeSet) (hb : b ∈ planeSet)
    (flat : ∀ i, rate (p i)=0) (ok : FitsAt p m ε 0)
    (nz : rate b ≠ 0) (v : ℝ) : Reaches p m ε b v := by
  refine (reaches_iff hp hb v).mpr ⟨v / rate b,?_,mul_div_cancel₀ _ nz⟩
  intro i
  have hi := ok i
  rw [flat i,zero_mul] at hi ⊢
  exact hi

theorem impossible_of_pair {i j : I} (h : ∀ e,
    |rate (p i)*e-m i| ≤ ε i → |rate (p j)*e-m j| ≤ ε j → False) :
    ¬ ∃ e, FitsAt p m ε e := by
  rintro ⟨e,t⟩
  exact h e (t i) (t j)

theorem point_target (hp : ∀ i, p i ∈ planeSet) (hb : b ∈ planeSet)
    (zero : rate b = 0) {e : ℝ} (ok : FitsAt p m ε e) (y : ℝ) :
    Reaches p m ε b y ↔ y = 0 := by
  rw [reaches_iff hp hb,zero]
  constructor
  · rintro ⟨t,_,h⟩
    simpa using h.symm
  · rintro rfl
    exact ⟨e,ok,zero_mul _⟩

theorem on_band {possible : ℝ → Prop} {l u : ℝ}
    (range : ∀ y, possible y ↔ l ≤ y ∧ y ≤ u) (ok : l ≤ u) (δ : ℝ) :
    (∀ y, possible y → |y| ≤ δ) ↔ max |l| |u| ≤ δ := by
  constructor
  · intro h
    exact max_le (h l ((range l).mpr ⟨le_rfl,ok⟩)) (h u ((range u).mpr ⟨ok,le_rfl⟩))
  · intro h y inside
    obtain ⟨lo,hi⟩ := (range y).mp inside
    exact abs_le.mpr ⟨(abs_le.mp (le_max_left _ _ |>.trans h)).1.trans lo,
      hi.trans (abs_le.mp (le_max_right _ _ |>.trans h)).2⟩


/-- Even one value inside the tolerance band distinguishes a known miss
    from a possible miss. Both endpoints of the proposed range are attained. -/
theorem can_pass {possible : ℝ → Prop} {l u δ : ℝ}
    (range : ∀ y, possible y ↔ l ≤ y ∧ y ≤ u) (ok : l ≤ u) (pos : 0 ≤ δ) :
    (∃ y, possible y ∧ |y| ≤ δ) ↔ l ≤ δ ∧ -δ ≤ u := by
  constructor
  · rintro ⟨v,h,a⟩
    exact ⟨((range v).mp h).1.trans (abs_le.mp a).2,
      (abs_le.mp a).1.trans ((range v).mp h).2⟩
  · rintro ⟨lo,hi⟩
    exact ⟨max l (-δ),(range _).mpr ⟨le_max_left _ _,max_le ok hi⟩,
      abs_le.mpr ⟨le_max_right _ _,max_le lo (by linarith)⟩⟩

theorem can_fail {possible : ℝ → Prop} {l u δ : ℝ}
    (range : ∀ y, possible y ↔ l ≤ y ∧ y ≤ u) (ok : l ≤ u) :
    (∃ y, possible y ∧ δ < |y|) ↔ δ < max |l| |u| := by
  rw [← not_le,← on_band range ok]
  simp only [not_forall,not_le,exists_prop]

/-- With no structure linking inputs, only direct readings on the same
    input constrain the new value. Preserve a feasible old function elsewhere. -/
theorem direct {X : Type} {sample : I → X} (x : X)
    (f : X → ℝ) (h : ∀ i, |f (sample i) - m i| ≤ ε i) (y : ℝ) :
    (∃ g : X → ℝ, (∀ i, |g (sample i) - m i| ≤ ε i) ∧ g x = y) ↔
      ∀ i, sample i = x → |y - m i| ≤ ε i := by
  classical
  constructor
  · rintro ⟨g,t,rfl⟩ i r
    rw [← r]
    exact t i
  · intro allowed
    refine ⟨fun z => if z=x then y else f z,?_,ite_eq_left rfl⟩
    intro i
    by_cases hx : sample i = x
    · simp only [ite_eq_left hx]
      exact allowed i hx
    · simp only [ite_eq_right hx]
      exact h i

/-- In the reference exercise a guarantee of .04 fails even though a
    perfect return is possible. The endpoint .05 is attained. -/
theorem worked :
    (∀ f, valid f → |err f testPoint| ≤ 1/50 → |err f nextPoint| ≤ 1/20) ∧
    (∃ f, valid f ∧ err f testPoint = 1/50 ∧ err f nextPoint = 1/20) ∧
    (∃ f, valid f ∧ err f testPoint = 0 ∧ err f nextPoint = 0) := by
  refine ⟨(price_at_next (by norm_num) _).mpr (by norm_num),?_,?_⟩
  · obtain ⟨h,e⟩ := attains (1/50)
    exact ⟨_,h,e,by rw [five_halves h,e];norm_num⟩
  · obtain ⟨h,e⟩ := attains 0
    exact ⟨_,h,e,by rw [five_halves h,e];norm_num⟩

end WindowBridge.Tolerance
