import WindowBridge

/- Only the five request templates and their imports are available here.
   In particular WindowBridge.discarded_distance is a Prop-valued definition.
   It is not available as a proof. We vary the reported quantity before
   specializing the comparison to the requested expression. -/
noncomputable section
namespace WindowBridge.Meaning
open CollisionRing
open scoped RealInnerProductSpace

def Same {X : Type} (P Q : X → Prop) : Prop := ∀ x, P x ↔ Q x

/-- The extra condition must hold wherever the promise could fail.
This theorem uses classical logic for the reverse implication. -/
theorem guard_iff {X : Type} (P G : X → Prop) :
    Same P (fun x => G x → P x) ↔ (∀ x, ¬ P x → G x) := by
  constructor
  · intro h x bad
    by_contra absent
    exact bad ((h x).mpr (fun g => (absent g).elim))
  · intro h x
    constructor
    · exact fun good _ => good
    · intro step
      by_contra bad
      exact bad (step (h x bad))

theorem true_guard {X : Type} (P : X → Prop) :
    Same P (fun x => True → P x) :=
  (guard_iff P (fun _ => True)).mpr (fun _ _ => True.intro)

theorem denial_guard {X : Type} (P : X → Prop) :
    Same P (fun x => (¬ P x) → P x) :=
  (guard_iff P (fun x => ¬ P x)).mpr (fun _ bad => bad)

theorem circular_iff {X : Type} (P : X → Prop) :
    Same P (fun x => P x → P x) ↔ ∀ x, P x := by
  constructor
  · exact fun h x => (h x).mpr (fun p => p)
  · exact fun h x => ⟨fun p _ => p, fun _ => h x⟩

/- These two shapes still name the requested input and output. -/
def OriginalX (b : V) : ℝ := b 0/2
def AddedZero (b : V) : ℝ := b 0/2 + 0
def OnPlane (b : V) : ℝ := b 0/2 + (2*b 0+2*b 1+b 2-9)

theorem x_anchor : OriginalX = WindowBridge.lastX := rfl

theorem zero_ext : AddedZero = WindowBridge.lastX := by
  funext b
  exact add_zero _

theorem on_plane_iff (b : V) :
    OnPlane b = WindowBridge.lastX b ↔ 2*b 0+2*b 1+b 2=9 := by
  unfold OnPlane WindowBridge.lastX
  constructor <;> intro h <;> linarith

theorem on_circle (b : V) (hb : onCircle b) :
    OnPlane b = WindowBridge.lastX b := by
  apply (on_plane_iff b).mpr
  have dot (x y : V) : ⟪x,y⟫ = x 0*y 0 + x 1*y 1 + x 2*y 2 := by
    rw [PiLp.inner_apply, Fin.sum_univ_three]
    simp [mul_comm]
  have p := hb.1
  rw [inner_sub_left, dot, dot] at p
  norm_num [C,N] at p
  linarith

theorem at_zero :
    WindowBridge.lastX (0 : V) = 0 ∧ OnPlane (0 : V) = -9 := by
  norm_num [WindowBridge.lastX, OnPlane]

theorem changed_function : OnPlane ≠ WindowBridge.lastX := by
  intro h
  have eq := congrFun h 0
  rw [at_zero.1,at_zero.2] at eq
  norm_num at eq

def Exact (q : ℝ) : Prop := q = 81/8
def Scaled (q : ℝ) : Prop := 8*q = 81
def Upper (q : ℝ) : Prop := q ≤ 11
def Decimal (q : ℝ) : Prop := q = 10.125

theorem scaled_iff : Same Exact Scaled := by
  intro q
  unfold Exact Scaled
  constructor <;> intro h <;> linarith

theorem decimal_iff : Same Exact Decimal := by
  intro q
  unfold Exact Decimal
  have e : (81:ℝ) / 8 = 10.125 := by norm_num
  rw [e]

theorem only_forward (q : ℝ) (h : Exact q) : Upper q := by
  unfold Exact at h
  unfold Upper
  linarith

theorem witness_ten : Upper 10 ∧ ¬ Exact 10 := by
  norm_num [Upper, Exact]

theorem not_recoverable : ¬ (∀ q : ℝ, Upper q → Exact q) :=
  fun h => witness_ten.2 (h 10 witness_ten.1)

theorem circular_witness : (Exact 10 → Exact 10) ∧ ¬ Exact 10 :=
  ⟨fun h => h, witness_ten.2⟩

theorem not_circular : ¬ Same Exact (fun q => Exact q → Exact q) :=
  fun h => witness_ten.2 ((circular_iff Exact).mp h 10)

/- Actual export shapes. The comparison reads their bodies by the same
   structural rules as the requester, then matches proof or definition rows. -/
def Original : Prop := dist other blueOut ^ 2 = 81/8
def WithTrue : Prop := True → dist other blueOut ^ 2 = 81/8
def WithDenial : Prop := (¬ dist other blueOut ^ 2 = 81/8) → dist other blueOut ^ 2 = 81/8
def WithAnswer : Prop := dist other blueOut ^ 2 = 81/8 → dist other blueOut ^ 2 = 81/8
def WithScale : Prop := 8 * dist other blueOut ^ 2 = 81
def WithBound : Prop := dist other blueOut ^ 2 ≤ 11
def WithDecimal : Prop := dist other blueOut ^ 2 = 10.125

theorem anchor : Original = WindowBridge.discarded_distance := rfl
theorem specialization : Original = Exact (dist other blueOut ^ 2) := rfl
theorem transport_true : WindowBridge.discarded_distance ↔ WithTrue :=
  true_guard Exact (dist other blueOut ^ 2)
theorem transport_denial : WindowBridge.discarded_distance ↔ WithDenial :=
  denial_guard Exact (dist other blueOut ^ 2)
theorem transport_scale : WindowBridge.discarded_distance ↔ WithScale :=
  scaled_iff (dist other blueOut ^ 2)
theorem transport_decimal : WindowBridge.discarded_distance ↔ WithDecimal :=
  decimal_iff (dist other blueOut ^ 2)
theorem specialize_bound : WindowBridge.discarded_distance → WithBound :=
  only_forward (dist other blueOut ^ 2)
theorem specialize_circle :
    WithAnswer = (Exact (dist other blueOut ^ 2) → Exact (dist other blueOut ^ 2)) := rfl

/-- A closed iff between two true propositions alone cannot guard a rewrite. -/
theorem closed_trap {A B : Prop} (a : A) (b : B) : A ↔ B :=
  ⟨fun _ => b, fun _ => a⟩

end WindowBridge.Meaning
