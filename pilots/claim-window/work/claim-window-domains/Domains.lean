import Meaning
import CircleOnly
import DomainHandoff

/- The three regions belong to the request. No submission is imported.
   The same frozen definitions underlie all three choices. -/
noncomputable section
namespace WindowBridge.Domains
open CollisionRing
open ClaimWindow.Handoff

def Circle : Set V := {b | onCircle b}
def Plane : Set V := {b | RoomA.InPlane b}
def Space : Set V := Set.univ

inductive Region where
  | circle | plane | space

def inputs : Region → Set V
  | .circle => Circle
  | .plane => Plane
  | .space => Space

def rank : Region → Nat
  | .circle => 0
  | .plane => 1
  | .space => 2

def Keeps (f : V → ℝ) (d : Region) : Prop := Set.EqOn f lastX (inputs d)

theorem circle_plane : Circle ⊆ Plane :=
  fun b hb => (RoomA.plane_iff b).mpr hb.1

theorem plane_space : Plane ⊆ Space := Set.subset_univ Plane

theorem not_plane_circle : ¬ Plane ⊆ Circle :=
  fun h => RoomA.misses_circle (h RoomA.separator.1)

theorem zero_out : (0 : V) ∉ Plane := by
  change ¬ RoomA.InPlane 0
  norm_num [RoomA.InPlane]

theorem not_space_plane : ¬ Space ⊆ Plane :=
  fun h => zero_out (h (Set.mem_univ (0 : V)))

theorem subset_iff (d e : Region) :
    inputs d ⊆ inputs e ↔ rank d ≤ rank e := by
  have anti : ¬ Space ⊆ Circle := fun h => not_space_plane (h.trans circle_plane)
  cases d <;> cases e <;>
    simp [inputs, rank, circle_plane, plane_space, circle_plane.trans plane_space,
      not_plane_circle, not_space_plane, anti]

/-- A guarantee from the checked domain alone. -/
theorem transfer (checked needed : Region) :
    (∀ f g : V → ℝ, Set.EqOn f g (inputs checked) → Set.EqOn f g (inputs needed)) ↔
    rank needed ≤ rank checked :=
  (real_transfer_iff _ _).trans (subset_iff _ _)

/-- The remaining obligation for a particular delivered formula. -/
theorem remaining {f : V → ℝ} {d : Region} (need : Region) (h : Keeps f d) :
    Keeps f need ↔ Set.EqOn f lastX (inputs need \ inputs d) :=
  remainder_iff (inputs need) h

theorem circle_in (d : Region) : Circle ⊆ inputs d :=
  (subset_iff .circle d).mpr (Nat.zero_le _)

theorem original_all (d : Region) : Keeps lastX d := fun _ _ => rfl

theorem added_zero_all (d : Region) : Keeps Meaning.AddedZero d := by
  rw [Meaning.zero_ext]
  exact original_all d

theorem plane_law (d : Region) :
    Keeps Meaning.OnPlane d ↔ rank d ≤ rank .plane := by
  rw [← subset_iff]
  constructor
  · intro eq b hb
    exact (Meaning.on_plane_iff b).mp (eq hb)
  · intro sub b hb
    exact (Meaning.on_plane_iff b).mpr (sub hb)

theorem plane_failure : ¬ Keeps Meaning.OnPlane .space := by
  intro h
  have e := h (show (0 : V) ∈ inputs .space from Set.mem_univ _)
  rw [Meaning.at_zero.1, Meaning.at_zero.2] at e
  norm_num at e

theorem circle_law (d : Region) :
    Keeps RoomA.CircleOnly d ↔ rank d ≤ rank .circle := by
  constructor
  · intro eq
    by_contra lack
    have incl : Plane ⊆ inputs d :=
      (subset_iff .plane d).mpr (show 1 ≤ rank d from Nat.lt_of_not_ge lack)
    exact RoomA.false_pass.2.2 (eq.mono incl)
  · intro le b hb
    exact RoomA.on_circle b ((subset_iff d .circle).mpr le hb)

theorem circle_failure (d : Region) (p : rank .plane ≤ rank d) :
    ∃ b ∈ inputs d, lastX b = 2 ∧ RoomA.CircleOnly b = 0 :=
  ⟨RoomA.testPoint, (subset_iff .plane d).mpr p RoomA.separator.1, RoomA.separator.2⟩

/- Verified inputs to the three dependent PAL-v2 propositions. A choice of
   domain cannot silently drop a prerequisite of another retained promise. -/
def Side (f : V → ℝ) : Prop :=
  ∀ {b : V}, onCircle b → dist b blueOut ^ 2 = 9*(f b-1)

def Smooth (f : V → ℝ) : Prop :=
  ∀ {b : V}, onCircle b → (normalOnly N b ↔ f b = 1)

def Depth (f : V → ℝ) : Prop :=
  ∀ {b : V}, onCircle b → b 2=1 → f b=1 ∨ f b=17/8

theorem side_anchor : Side lastX = WindowBridge.side_from_x := rfl
theorem smooth_anchor : Smooth lastX = WindowBridge.smooth_iff_one := rfl
theorem depth_anchor : Depth lastX = WindowBridge.same_depth := rfl

theorem use_on_circle {f : V → ℝ} {d : Region} (h : Keeps f d) :
    ∀ {b : V}, onCircle b → f b = lastX b :=
  fun {_} hb => h (circle_in d hb)

theorem side_transport {f : V → ℝ} {d : Region} (h : Keeps f d) :
    Side f ↔ WindowBridge.side_from_x := by
  rw [← side_anchor]
  constructor
  · intro e b hb
    rw [← use_on_circle h hb]
    exact e hb
  · intro e b hb
    rw [use_on_circle h hb]
    exact e hb

theorem smooth_transport {f : V → ℝ} {d : Region} (h : Keeps f d) :
    Smooth f ↔ WindowBridge.smooth_iff_one := by
  rw [← smooth_anchor]
  constructor
  · intro e b hb
    rw [← use_on_circle h hb]
    exact e hb
  · intro e b hb
    rw [use_on_circle h hb]
    exact e hb

theorem depth_transport {f : V → ℝ} {d : Region} (h : Keeps f d) :
    Depth f ↔ WindowBridge.same_depth := by
  rw [← depth_anchor]
  constructor
  · intro e b hb hz
    rw [← use_on_circle h hb]
    exact e hb hz
  · intro e b hb hz
    rw [use_on_circle h hb]
    exact e hb hz

/- The two edits generate an entire family. Two observations determine
   its coefficients. No such finite claim is made for arbitrary formulas. -/
def mix (a p : ℝ) (b : V) : ℝ :=
  lastX b + a * (RoomA.CircleOnly b - lastX b) + p * (Meaning.OnPlane b - lastX b)

theorem family_circle (a p : ℝ) : Keeps (mix a p) .circle := by
  intro b hb
  rw [mix, RoomA.on_circle b hb, Meaning.on_circle b hb]
  ring

theorem at_probe (a p : ℝ) : mix a p RoomA.testPoint = 2 - 2*a := by
  have e := (Meaning.on_plane_iff _).mpr RoomA.separator.1
  rw [mix,e,RoomA.separator.2.1,RoomA.separator.2.2]
  ring

theorem at_origin (a p : ℝ) : mix a p (0 : V) = -9*p := by
  rw [mix,RoomA.zero_probe.2,Meaning.at_zero.1,Meaning.at_zero.2]
  ring

theorem family_plane (a p : ℝ) : Keeps (mix a p) .plane ↔ a = 0 := by
  constructor
  · intro h
    have e := h (show RoomA.testPoint ∈ inputs .plane from RoomA.separator.1)
    rw [at_probe,RoomA.separator.2.1] at e
    linarith
  · intro e b hb
    rw [mix,e,(Meaning.on_plane_iff b).mpr hb]
    ring

theorem family_space (a p : ℝ) : Keeps (mix a p) .space ↔ a = 0 ∧ p = 0 := by
  constructor
  · intro h
    have u := (family_plane a p).mp (Set.EqOn.mono plane_space h)
    have v := h (show (0 : V) ∈ inputs .space from Set.mem_univ _)
    rw [at_origin,Meaning.at_zero.1] at v
    exact ⟨u,by linarith⟩
  · rintro ⟨rfl,rfl⟩ b _
    simp [mix]

theorem two_readings (a p c q : ℝ) :
    (mix a p RoomA.testPoint = mix c q RoomA.testPoint ∧ mix a p 0 = mix c q 0) ↔
      (a = c ∧ p = q) := by
  rw [at_probe,at_probe,at_origin,at_origin]
  constructor
  · rintro ⟨x,y⟩
    constructor <;> linarith
  · rintro ⟨rfl,rfl⟩
    exact ⟨rfl,rfl⟩

end WindowBridge.Domains
