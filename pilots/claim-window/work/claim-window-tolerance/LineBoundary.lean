import Centimetres
/- A single quadratic function can reproduce the entire observed line while
   satisfying the stronger circle condition. Its values elsewhere can differ. -/
noncomputable section
namespace WindowBridge.LineBoundary
open CollisionRing RoomA RoomA.Budget RoomA.Band

def Endpoints (u : V → ℝ) (η m ε : ℝ) : Prop :=
  QuadraticOn planeSet u ∧ |u blueOut| ≤ η ∧ |u other| ≤ η ∧ |u testPoint - m| ≤ ε

def trace (u : V → ℝ) (x : ℝ) := u (chordPoint x)

variable {u : V → ℝ} {η m ε : ℝ}

theorem restrict (h : Fits u η m ε) : Endpoints u η m ε :=
  ⟨h.1,h.2.1 _ marks.1,h.2.1 _ marks.2.2.1,h.2.2⟩

/-- One witness works for all inputs simultaneously. -/
theorem extend_trace (h : Endpoints u η m ε) :
    ∃ v, Fits v η m ε ∧ trace v = trace u := by
  let v := extend (u blueOut) (u other) (u testPoint)
  have good : Fits v η m ε := extend_fits h.2.1 h.2.2.1 h.2.2.2
  refine ⟨v,good,?_⟩
  funext x
  obtain ⟨a,b,s⟩ := reads (u blueOut) (u other) (u testPoint)
  unfold trace
  rw [interpolation good.1,interpolation h.1]
  unfold v
  rw [a,b,s]

/-- A downstream reader may ask any question about the *whole* trace.
    This does not certify the original u outside the line. -/
theorem all_trace_queries (η m ε : ℝ) (P : (ℝ → ℝ) → Prop) :
    (∃ u, Endpoints u η m ε ∧ P (trace u)) ↔
    (∃ v, Fits v η m ε ∧ P (trace v)) := by
  constructor
  · rintro ⟨u,h,p⟩
    obtain ⟨v,hv,e⟩ := extend_trace h
    exact ⟨v,hv,by rwa [e]⟩
  · rintro ⟨v,h,p⟩
    exact ⟨v,restrict h,p⟩

theorem point_range (hη : 0 ≤ η) (hε : 0 ≤ ε) (x m y : ℝ) :
    (∃ u, Endpoints u η m ε ∧ u (chordPoint x) = y) ↔
    |y-source x*m| ≤ width x η ε :=
  (all_trace_queries η m ε (fun f => f x = y)).trans (reachable hη hε x m y)

theorem guarantee_iff (hη : 0 ≤ η) (hε : 0 ≤ ε) (x m δ : ℝ) :
    (∀ u, Endpoints u η m ε → |u (chordPoint x)| ≤ δ) ↔
    |source x*m| + width x η ε ≤ δ := by
  rw [← guarantee hη hε]
  constructor
  · exact fun h v hv => h v (restrict hv)
  · intro h u hu
    obtain ⟨v,hv,e⟩ := extend_trace hu
    have same : v (chordPoint x) = u (chordPoint x) := congrFun e x
    rw [← same]
    exact h v hv

/-- An arbitrary extra linear term normal to the line changes no observation
    on it. The entire trace can be given, with no rounding whatever. -/
def tilt (u : V → ℝ) (k : ℝ) (v : V) := u v + k * (v 2 - 1)

theorem tilt_trace (u : V → ℝ) (k : ℝ) : trace (tilt u k) = trace u := by
  funext x
  simp [trace,tilt,chordPoint]

theorem tilt_fits (h : Endpoints u η m ε) (k : ℝ) :
    Endpoints (tilt u k) η m ε := by
  obtain ⟨q,a,b,s⟩ := h
  refine ⟨?_,?_,?_,?_⟩
  · obtain ⟨A,B,C,D,E,F,G,H,I,J,hq⟩ := q
    refine ⟨A,B,C,D,E,F,G,H,I+k,J-k,?_⟩
    intro v hv
    rw [tilt,hq v hv]
    ring
  · simpa [tilt,blueOut] using a
  · simpa [tilt,other] using b
  · simpa [tilt,testPoint] using s

theorem any_off_line (h : Endpoints u η m ε) {v : V} (off : v 2 ≠ 1) (y : ℝ) :
    ∃ w, Endpoints w η m ε ∧ trace w = trace u ∧ w v = y := by
  let k := (y-u v) / (v 2-1)
  refine ⟨tilt u k,tilt_fits h k,tilt_trace u k,?_⟩
  unfold tilt k
  rw [div_mul_cancel₀ _ (sub_ne_zero.mpr off)]
  ring

theorem on_line {v : V} (p : InPlane v) (z : v 2 = 1) : v = chordPoint (v 0) := by
  unfold InPlane at p
  ext i
  fin_cases i <;> norm_num [chordPoint] <;> linarith

/-- The exact set of inputs with a finite error bound under the smaller
    receipt, among inputs on the collision plane. -/
theorem bounded_iff (hη : 0 ≤ η) (hε : 0 ≤ ε) (m : ℝ) {v : V} (p : InPlane v) :
    (∃ M : ℝ, ∀ u, Endpoints u η m ε → |u v| ≤ M) ↔ v 2 = 1 := by
  constructor
  · rintro ⟨M,h⟩
    by_contra off
    have g : Fits (extend 0 0 m) η m ε := extend_fits
      (by simpa using hη) (by simpa using hη) (by simpa using hε)
    obtain ⟨u,hu,_,e⟩ := any_off_line (restrict g) off (M+1)
    have hh := h u hu
    rw [e] at hh
    linarith [le_abs_self (M+1)]
  · intro z
    have g := (guarantee_iff hη hε (v 0) m (|source (v 0)*m| + width (v 0) η ε)).mpr le_rfl
    exact ⟨_,fun u h => by simpa only [← on_line p z] using g u h⟩

/-- At one off-line point of the circle a zero trace can still coexist
    with a unit error. One must supply more if the promise moves. -/
theorem lost_outside :
    ∃ u, Endpoints u 0 0 0 ∧ trace u = (fun _ => 0) ∧
      onCircle !₂[4,1,-1] ∧ u !₂[4,1,-1] = 1 ∧ ¬ Fits u 0 0 0 := by
  let f : V → ℝ := fun _ => 0
  have z : Endpoints f 0 0 0 := by
    refine ⟨⟨0,0,0,0,0,0,0,0,0,0,?_⟩,?_,?_,?_⟩ <;> simp [f]
  obtain ⟨u,hu,t,h⟩ := any_off_line z (v := !₂[4,1,-1]) (by norm_num) 1
  refine ⟨u,hu,t,marks.2.2.2.1,h,?_⟩
  intro q
  have w := q.2.1 _ marks.2.2.2.1
  rw [h] at w
  norm_num at w

end WindowBridge.LineBoundary
