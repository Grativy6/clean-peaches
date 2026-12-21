import PALUse
import CircleOnly

/- A positive control for the unrestricted handoff theorem.
   A supplier MUST justify the form of its expression. These results
   do not infer affinity from any number of successful samples. -/
noncomputable section
namespace WindowBridge.RoomB
open CollisionRing

/-- Explicit affine scalar expression in the three PAL coordinates. -/
def affine (g : V → ℝ) : Prop :=
  ∃ a b c d : ℝ, ∀ v, g v = a*v 0+b*v 1+c*v 2+d

def signedPlane (v : V) : ℝ := 2*v 0+2*v 1+v 2-9
def third : V := !₂[13/4,1/4,2]
def three (g : V → ℝ) : Prop :=
  g blueOut = lastX blueOut ∧ g other = lastX other ∧ g third = lastX third

theorem triple_on_circle : onCircle blueOut ∧ onCircle other ∧ onCircle third := by
  have test (x : V) (e : RoomA.InPlane x) (h : RoomA.CircleOnly x=lastX x) :
      onCircle x := (RoomA.exact_on_plane x e).mp h
  refine ⟨test blueOut ?_ ?_, test other ?_ ?_, test third ?_ ?_⟩ <;>
    norm_num [RoomA.InPlane, RoomA.CircleOnly, lastX, blueOut, other, third]

theorem read_three {g : V → ℝ} (h : Set.EqOn g lastX circle) : three g :=
  ⟨h triple_on_circle.1, h triple_on_circle.2.1, h triple_on_circle.2.2⟩

/-- For affine replacements the unobserved freedom is exactly one
    multiple of the signed plane equation. -/
theorem affine_residual {g : V → ℝ} (form : affine g) :
    three g ↔ ∃! t : ℝ, ∀ v, g v = lastX v + t * signedPlane v := by
  constructor
  · obtain ⟨a,b,c,d,e⟩ := form
    rintro ⟨x,y,z⟩
    rw [e] at x y z
    norm_num [blueOut,other,third,lastX] at x y z
    have ha : a=1/2+2*c := by linarith only [x,y,z]
    have hb : b=2*c := by linarith only [x,y,z]
    have hd : d= -9*c := by linarith only [x,y,z]
    have shape (v : V) : g v=lastX v+c*signedPlane v := by
      rw [e,ha,hb,hd]
      unfold lastX signedPlane
      ring
    refine ⟨c, shape, fun t h => ?_⟩
    have u := (h 0).symm.trans (shape 0)
    norm_num [signedPlane] at u
    linarith only [u]
  rintro ⟨t,h,_⟩
  apply read_three
  intro v hv
  rw [h]
  have zero : signedPlane v = 0 := sub_eq_zero.mpr (on_plane hv)
  rw [zero,mul_zero,add_zero]

theorem three_plane {g : V → ℝ} (form : affine g) :
    three g ↔ Set.EqOn g lastX plane := by
  constructor
  · intro tests
    obtain ⟨t,h,_⟩ := (affine_residual form).mp tests
    intro v hv
    have zero : signedPlane v = 0 := sub_eq_zero.mpr hv
    rw [h,zero,mul_zero,add_zero]
  exact fun same => read_three (same.mono (fun _ h => on_plane h))

theorem affine_use_iff (needed : Set V) :
    (∀ g : V → ℝ, affine g → uses g → Set.EqOn g lastX needed) ↔ needed ⊆ plane := by
  constructor
  · intro all
    have shape : affine Meaning.OnPlane := by
      refine ⟨5/2,2,1,-9,fun v => ?_⟩
      unfold Meaning.OnPlane
      ring
    exact (this_edit_iff needed).mp (all _ shape original_break.1)
  intro sub g form old
  exact ((three_plane form).mp (read_three ((uses_iff g).mp old))).mono sub

theorem fourth_point {g : V → ℝ} (form : affine g) (tests : three g) (v : V) (off : v ∉ plane) :
    g v=lastX v ↔ g=lastX := by
  obtain ⟨t,h,_⟩ := (affine_residual form).mp tests
  constructor
  · intro eq
    have nz : signedPlane v≠0 := fun zero => off (sub_eq_zero.mp zero)
    have z : t*signedPlane v=0 := by linarith only [h v, eq]
    have ht := (mul_eq_zero.mp z).resolve_right nz
    funext u
    simp [h u,ht]
  exact fun a => congrFun a v

theorem shape_matters :
    uses RoomA.CircleOnly ∧ three RoomA.CircleOnly ∧
    RoomA.CircleOnly 0=lastX 0 ∧ ¬affine RoomA.CircleOnly ∧ RoomA.CircleOnly≠lastX := by
  have h : Set.EqOn RoomA.CircleOnly lastX circle := fun {v} hv => RoomA.on_circle v hv
  have zero := RoomA.zero_probe.2.trans RoomA.zero_probe.1.symm
  have ne : RoomA.CircleOnly≠lastX := by
    intro eq
    have t := congrFun eq RoomA.testPoint
    rw [RoomA.separator.2.2, RoomA.separator.2.1] at t
    norm_num at t
  have off : (0:V) ∉ plane := by norm_num [plane]
  exact ⟨(uses_iff _).mpr h,read_three h,zero,
    fun form => ne ((fourth_point form (read_three h) _ off).mp zero),ne⟩

end WindowBridge.RoomB
