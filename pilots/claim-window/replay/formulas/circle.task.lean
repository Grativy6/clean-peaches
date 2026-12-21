import Formula

noncomputable section
namespace WindowBridge.Generated
open CollisionRing Domains Formula RoomA.Budget
set_option maxHeartbeats 3600000

def returned (b : V) : ℝ := (((b 0) / (2 : ℝ)) + (((2 : ℝ) * ((((b 0) ^ 2) + ((b 1) ^ 2)) + ((b 2) ^ 2))) - ((b 0) * ((((2 : ℝ) * (b 0)) + ((2 : ℝ) * (b 1))) + (b 2)))))

theorem expansion (b : V) : error returned b = (-2) * (b 0) * (b 1) + (-1) * (b 0) * (b 2) + (2) * (b 1)^2 + (2) * (b 2)^2 := by
  unfold error returned lastX
  ring

theorem shape : QuadraticOn Circle (error returned) := by
  refine ⟨(0), (2), (2), (-2), (-1), (0), (0), (0), (0), (0), ?_⟩
  intro b _
  rw [expansion]
  ring

theorem verdict : Keeps returned .circle := by
  apply (quad_circle shape).mpr
  norm_num [FiveOn, FiveExtra, RoomA.testPoint, error, returned, lastX, blueOut, incoming, other]

end WindowBridge.Generated
