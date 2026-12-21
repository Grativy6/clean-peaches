import Seventh

/- The same adversary at the top of the local degree-four reader.
   The proposed list is independent of any search in the browser. -/
noncomputable section
namespace WindowBridge.RoomA.Degree
open CollisionRing

def eighth : V := !₂[13/4,7/4,-1]
def ninth : V := !₂[9/4,9/4,0]
def nine : Fin 9 → V :=
  ![blueOut, incoming, other, !₂[4,1,-1], !₂[5/2,1,2], sixth, seventh, eighth, ninth]

def trick (v : V) := trap v * (4*v 0-13)

theorem quartic_bound : AtMost 4 trick :=
  .mul cubic_bound (AtMost.affine 4 0 0 (-13) (fun _ => by ring))

theorem final_marks : onCircle eighth ∧ onCircle ninth := by
  constructor
  all_goals
    apply (exact_on_plane _ (by norm_num [InPlane, eighth, ninth])).mp
    norm_num [lastX, CircleOnly, eighth, ninth]

theorem nine_inside (i : Fin 9) : onCircle (nine i) := by
  obtain ⟨a,b,c,d,e⟩ := Budget.marks
  obtain ⟨f,g⟩ := extra_marks
  obtain ⟨h,j⟩ := final_marks
  fin_cases i <;> simp [nine,a,b,c,d,e,f,g,h,j]

set_option maxHeartbeats 800000 in
theorem nine_distinct : Function.Injective nine := by
  intro i j eq
  have x := congrArg (fun v : V => v 0 + 10*v 1) eq
  fin_cases i <;> fin_cases j <;>
    first | rfl | norm_num [nine,blueOut,incoming,other,sixth,seventh,eighth,ninth] at x

theorem first_eight (i : Fin 8) : trick (nine i.castSucc) = 0 := by
  fin_cases i <;>
    norm_num [trick, trap, nine, blueOut, incoming, other, sixth, seventh, eighth]

theorem quartic_controls :
    Budget.FiveExtra trick ∧ ∀ t : ℝ, trick (t • blueOut) = 0 := by
  obtain ⟨a,b,c,d,e⟩ := false_pass.2.1
  constructor
  · simp [Budget.FiveExtra, trick, a,b,c,d,e]
  · intro t
    rw [trick, false_pass.2.2.2 t, zero_mul]

theorem different_ninth :
    onCircle ninth ∧ lastX ninth = 9/8 ∧ lastX ninth + trick ninth = -99/2 :=
  ⟨final_marks.2, by norm_num [lastX, ninth, trick, trap]⟩

theorem exact_nine {g : V → ℝ} (bound : AtMost 4 (fun v => g v - lastX v)) :
    (∀ i, g (nine i) = lastX (nine i)) ↔
      Set.EqOn g lastX {v | onCircle v} := by
  simpa only [sub_eq_zero, Set.EqOn, Set.mem_ofPred_eq] using
    enough bound (by decide : 2*4 < 9) nine nine_inside nine_distinct

end WindowBridge.RoomA.Degree
