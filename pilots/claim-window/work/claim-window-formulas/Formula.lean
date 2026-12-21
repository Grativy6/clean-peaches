import Domains
import AffineHandoff
import QuadraticBudget

/- Uses only the frozen request and the integrated room proofs. Every
   generated certificate states which expression and which set it covers. -/
noncomputable section
namespace WindowBridge.Formula
open CollisionRing Domains
open RoomA.Budget

def P (b : V) : ℝ := 2*b 0+2*b 1+b 2-9
def Q (b : V) : ℝ := 2*((b 0)^2+(b 1)^2+(b 2)^2)-b 0*(2*b 0+2*b 1+b 2)

theorem plane_input {b : V} : b ∈ Plane ↔ P b = 0 := by
  change RoomA.InPlane b ↔ P b = 0
  unfold RoomA.InPlane P
  constructor <;> intro h <;> linarith

theorem circle_input {b : V} : b ∈ Circle ↔ P b = 0 ∧ Q b = 0 := by
  have eq : (Q b = 0) ↔ RoomA.CircleOnly b = lastX b := by
    unfold Q RoomA.CircleOnly lastX
    constructor <;> intro h <;> linarith
  constructor
  · intro h
    exact ⟨plane_input.mp (circle_plane h), eq.mpr (RoomA.on_circle b h)⟩
  · rintro ⟨p,q⟩
    exact (RoomA.exact_on_plane b (plane_input.mpr p)).mp (eq.mp q)

/-- Used only after an exact polynomial identity has been checked. -/
theorem circle_certificate (g a c : V → ℝ)
    (algebra : ∀ b, g b - lastX b = a b * P b + c b * Q b) : Keeps g .circle := by
  intro b hb
  obtain ⟨p,q⟩ := circle_input.mp hb
  exact sub_eq_zero.mp (by rw [algebra,p,q]; ring)

theorem plane_certificate (g a : V → ℝ)
    (algebra : ∀ b, g b - lastX b = a b * P b) : Keeps g .plane := by
  intro b hb
  exact sub_eq_zero.mp (by rw [algebra,plane_input.mp hb,mul_zero])

theorem space_certificate (g : V → ℝ)
    (algebra : ∀ b, g b - lastX b = 0) : Keeps g .space :=
  fun b _ => sub_eq_zero.mp (algebra b)

theorem witness {g : V → ℝ} {d : Region} (b : V) (inside : b ∈ inputs d)
    (apart : g b ≠ lastX b) : ¬ Keeps g d :=
  fun h => apart (h inside)

theorem affine_circle {g : V → ℝ} (shape : RoomB.affine g) :
    Keeps g .circle ↔ RoomB.three g := by
  constructor
  · exact RoomB.read_three
  · intro h
    exact ((RoomB.three_plane shape).mp h).mono circle_plane

theorem affine_plane {g : V → ℝ} (shape : RoomB.affine g) :
    Keeps g .plane ↔ RoomB.three g := (RoomB.three_plane shape).symm

theorem affine_space {g : V → ℝ} (shape : RoomB.affine g) :
    Keeps g .space ↔ RoomB.three g ∧ g 0 = lastX 0 := by
  constructor
  · intro h
    exact ⟨RoomB.read_three (h.mono (circle_in .space)), h (Set.mem_univ _)⟩
  · rintro ⟨h,z⟩
    rw [(RoomB.fourth_point shape h 0 zero_out).mp z]
    exact original_all _

def error (g : V → ℝ) (v : V) : ℝ := g v - lastX v

theorem zero_rule (g : V → ℝ) (d : Region) :
    Keeps g d ↔ ∀ b ∈ inputs d, error g b = 0 := by
  constructor
  · exact fun h _ hb => sub_eq_zero.mpr (h hb)
  · exact fun h b hb => sub_eq_zero.mp (h b hb)

theorem quad_circle {g : V → ℝ} (shape : QuadraticOn Circle (error g)) :
    Keeps g .circle ↔ FiveOn (error g) :=
  (zero_rule g .circle).trans (five_iff_circle shape).symm

theorem quad_plane {g : V → ℝ} (shape : QuadraticOn Plane (error g)) :
    Keeps g .plane ↔ FiveOn (error g) ∧ error g RoomA.testPoint = 0 := by
  rw [zero_rule]
  constructor
  · intro h
    exact ⟨from_circle (fun b hb => h b (circle_plane hb)), h _ RoomA.separator.1⟩
  · rintro ⟨c,t⟩
    exact (plane_iff_extra shape c RoomA.testPoint RoomA.separator.1 RoomA.misses_circle).mpr t

theorem quad_space {g : V → ℝ} (shape : QuadraticOn Space (error g)) :
    Keeps g .space ↔ FiveOn (error g) ∧ FiveExtra (error g) := by
  rw [zero_rule]
  constructor
  · intro h
    have c : FiveOn (error g) := from_circle (fun b _ => h b (Set.mem_univ _))
    exact ⟨c,(all_iff_five_extra shape c).mp (fun v => h v (Set.mem_univ _))⟩
  · rintro ⟨c,t⟩ b _
    exact (all_iff_five_extra shape c).mpr t b

/- The two inferred relations refer to different populations. -/
theorem use_limit (needed : Set V) :
    (∀ g : V → ℝ, RoomB.uses g → Set.EqOn g lastX needed) ↔ needed ⊆ Circle :=
  RoomB.use_handoff_iff needed

theorem affine_limit (needed : Set V) :
    (∀ g : V → ℝ, RoomB.affine g → RoomB.uses g → Set.EqOn g lastX needed) ↔
      needed ⊆ Plane := RoomB.affine_use_iff needed

end WindowBridge.Formula
