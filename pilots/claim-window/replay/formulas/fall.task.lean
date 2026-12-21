import Formula

noncomputable section
namespace WindowBridge.Generated
open CollisionRing Domains Formula RoomA.Budget
set_option maxHeartbeats 3600000

def returned (b : V) : ℝ := (((b 0) / (2 : ℝ)) + ((((b 0) - (2 : ℝ)) * (((2 : ℝ) * (b 0)) - (9 : ℝ))) * (((4 : ℝ) * (b 0)) - (17 : ℝ))))

theorem expansion (b : V) : error returned b = (8) * (b 0)^3 + (-86) * (b 0)^2 + (293) * (b 0) + (-306) := by
  unfold error returned lastX
  ring

def probe : V := !₂[(4),(1),(-1)]
theorem inside : probe ∈ inputs .circle := by
  apply Formula.circle_input.mpr
  norm_num [Formula.P, Formula.Q, probe]

theorem values : lastX probe = (2) ∧ returned probe = (4) := by
  norm_num [probe, lastX, returned]

theorem verdict : ¬ Keeps returned .circle := by
  apply Formula.witness probe inside
  rw [values.1, values.2]
  norm_num

end WindowBridge.Generated
