noncomputable section
namespace WindowBridge.Example35
open CollisionRing RoomA.Degree

theorem exact_error : (fun b => returned b - lastX b) = trap := by
  funext b
  unfold returned lastX trap
  ring

theorem degree_proof : AtMost 3 (fun b => returned b - lastX b) := by
  rw [exact_error]
  exact cubic_bound

theorem seven_rule :
    (∀ i, returned (seven i) = lastX (seven i)) ↔ Domains.Keeps returned .circle :=
  exact_seven degree_proof

theorem seventh_reading :
    onCircle seventh ∧ lastX seventh = 13/8 ∧ returned seventh = 79/32 := by
  refine ⟨extra_marks.2, ?_, ?_⟩ <;> norm_num [returned, lastX, seventh]
end WindowBridge.Example35

namespace WindowBridge.Example38
open CollisionRing RoomA.Degree

theorem exact_error : (fun b => returned b - lastX b) = trick := by
  funext b
  unfold returned lastX trick trap
  ring

theorem degree_proof : AtMost 4 (fun b => returned b - lastX b) := by
  rw [exact_error]
  exact quartic_bound

theorem nine_rule :
    (∀ i, returned (nine i) = lastX (nine i)) ↔ Domains.Keeps returned .circle :=
  exact_nine degree_proof

theorem ninth_reading :
    onCircle ninth ∧ lastX ninth = 9/8 ∧ returned ninth = -99/2 := by
  refine ⟨final_marks.2, ?_, ?_⟩ <;> norm_num [returned, lastX, ninth]
end WindowBridge.Example38
