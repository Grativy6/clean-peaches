import Formula

noncomputable section
namespace WindowBridge.Generated
open CollisionRing Domains Formula RoomA.Budget
set_option maxHeartbeats 3600000

def returned (b : V) : ℝ := (((b 0) / (2 : ℝ)) + ((((((2 : ℝ) * (b 0)) + ((2 : ℝ) * (b 1))) + (b 2)) - (9 : ℝ)) * (((b 0) * (b 1)) + (3 : ℝ))))

theorem expansion (b : V) : error returned b = (2) * (b 0)^2 * (b 1) + (2) * (b 0) * (b 1)^2 + (1) * (b 0) * (b 1) * (b 2) + (-9) * (b 0) * (b 1) + (6) * (b 0) + (6) * (b 1) + (3) * (b 2) + (-27) := by
  unfold error returned lastX
  ring

theorem verdict : Keeps returned .plane := by
  apply Formula.plane_certificate returned (fun b => (1) * (b 0) * (b 1) + (3))
  intro b
  unfold returned lastX Formula.P
  ring

end WindowBridge.Generated
