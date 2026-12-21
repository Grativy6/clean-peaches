/- Independent controls. Each returned formula above is identified by
   its workbench source and the frozen job bytes in verification.json. -/
namespace WindowBridge.Recipient
open CollisionRing RoomA RoomA.Budget RoomA.Band

/-- The regenerated observation interval and ring condition are exactly
    the premises of the sharp interpolation theorem on this request. -/
theorem assumptions (u : V → ℝ) :
    Selected0.consistent u ↔ Fits u (1/100) (3/2000) (1/400) := by
  change ((-1/1000 ≤ u testPoint ∧ u testPoint ≤ 1/250) ∧
    QuadraticOn planeSet u ∧ ∀ v, onCircle v → |u v| ≤ 1/100) ↔ _
  unfold Fits
  constructor
  · rintro ⟨⟨l,h⟩,q,c⟩
    exact ⟨q,c,abs_le.mpr ⟨by linarith,by linarith⟩⟩
  · rintro ⟨q,c,e⟩
    obtain ⟨l,h⟩ := abs_le.mp e
    exact ⟨⟨by linarith,by linarith⟩,q,c⟩

theorem possible (y : ℝ) :
    (∃ u, Selected0.consistent u ∧ u nextPoint = y) ↔
      -83/3600 ≤ y ∧ y ≤ 11/360 := by
  simp only [assumptions]
  rw [target_range (by norm_num) (by norm_num), abs_le]
  constructor <;> rintro ⟨h,l⟩ <;> constructor <;> linarith

theorem same_equation :
    Selected0.consistent = Selected1.consistent ∧
    Selected0.consistent = Selected2.consistent ∧
    Selected0.consistent = Selected3.consistent := ⟨rfl,rfl,rfl⟩

theorem at_requirement :
    Selected0.u nextPoint = 1/1000 ∧ Selected1.u nextPoint = 1/900 ∧
    Selected2.u nextPoint = 11/360 ∧ Selected3.u nextPoint = 1 := by
  norm_num [nextPoint,Selected0.u,Selected0.returned,Selected1.u,Selected1.returned,
    Selected2.u,Selected2.returned,Selected3.u,Selected3.returned]

/-- The added term is harmless exactly on the inputs it vanishes on.
    Removing it is a valid rewrite on this plane. -/
theorem plane_rewrite (b : V) (hp : InPlane b) :
    Selected0.u b = (2*b 2-1)^2/1000 := by
  unfold InPlane at hp
  unfold Selected0.u Selected0.returned
  rw [hp]
  ring

theorem off_plane :
    let b : V := !₂[1,0,0]
    ¬ InPlane b ∧ Selected0.u b - (2*b 2-1)^2/1000 = -1 := by
  norm_num [InPlane,Selected0.u,Selected0.returned]

theorem distinct_answers :
    (∃ u, Selected0.consistent u ∧ |u nextPoint| ≤ 3/100) ∧
    (∃ u, Selected0.consistent u ∧ 3/100 < |u nextPoint|) := by
  refine ⟨⟨_,Selected0.evidence,Selected0.target⟩,
    ⟨Selected2.u,Selected2.evidence,lt_of_not_ge Selected2.target⟩⟩

end WindowBridge.Recipient
