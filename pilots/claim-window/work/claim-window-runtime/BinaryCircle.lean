import PALChords

/- The request uses exact reals. An ordinary finite binary floating-point
   vector has a common power-of-two denominator. Signed zero belongs to
   the encoding, not the real point. -/
noncomputable section
namespace WindowBridge.BinaryCircle
open CollisionRing RoomA RoomA.Band

def Dyadic (v : V) : Prop :=
  ∃ n : ℕ, ∃ x y z : ℤ, v 0 * 2^n = x ∧ v 1 * 2^n = y ∧ v 2 * 2^n = z

abbrev Row := ℤ × ℤ × ℤ
abbrev Ticket := Row × Bool × Bool

def points : List Row :=
  [(8,8,4), (13,1,8), (10,4,8), (13,7,-4), (16,4,-4), (17,-1,4), (9,9,0), (18,0,0)]

def tickets : List Ticket :=
  [((8,8,4),false,false),
   ((13,1,8),false,false),
   ((10,4,8),false,false),
   ((13,7,-4),false,false),
   ((16,4,-4),false,false),
   ((17,-1,4),false,false),
   ((9,9,0),false,false),
   ((18,0,0),false,false),
   ((9,9,0),false,true),
   ((18,0,0),true,false),
   ((18,0,0),false,true),
   ((18,0,0),true,true)]

def velocity (p : Row) : V := !₂[(p.1:ℝ)/4, (p.2.1:ℝ)/4, (p.2.2:ℝ)/4]
def bitsOK (p : Row) (sy sz : Bool) : Prop :=
  (sy = true → p.2.1 = 0) ∧ (sz = true → p.2.2 = 0)

theorem inventory :
    points.length = 8 ∧ points.Nodup ∧ tickets.length = 12 ∧ tickets.Nodup := by
  decide

theorem pair_even {a b k : ℤ} (h : a^2+b^2=4*k) :
    a = 2*(a/2) ∧ b = 2*(b/2) := by
  have modfour (x : ℤ) : x^2 = 4*((x/2)^2+(x/2)*(x%2))+x%2 := by
    have e : (x%2)^2 = x%2 := by
      rcases (show x%2 = 0 ∨ x%2 = 1 by omega) with hn|hn <;> rw [hn] <;> norm_num
    calc
      _ = (2*(x/2)+x%2)^2 := by congr 1; omega
      _ = _ := by linarith
  have ha := modfour a
  have hb := modfour b
  omega

theorem descend (n : ℕ) (a b : ℤ)
    (h : a^2+b^2 = 90*((2:ℤ)^n)^2) :
    ∃ s t : ℤ, a = s*2^n ∧ b = t*2^n ∧ s^2+t^2 = 90 := by
  induction n generalizing a b with
  | zero =>
    refine ⟨a,b,by simp,by simp,?_⟩
    simpa using h
  | succ n ih =>
    rw [pow_succ (2:ℤ) n] at h ⊢
    obtain ⟨ha,hb⟩ := pair_even (a:=a) (b:=b) (k:=90*((2:ℤ)^n)^2) (by linarith)
    have e : (a/2)^2+(b/2)^2 = 90*((2:ℤ)^n)^2 := by
      rw [ha,hb] at h
      linarith
    obtain ⟨s,t,ea,eb,r⟩ := ih _ _ e
    exact ⟨s,t,by linarith,by linarith,r⟩

theorem small_squares (a : ℤ) (h : a^2 ≤ 90) :
    a^2=0 ∨ a^2=1 ∨ a^2=4 ∨ a^2=9 ∨ a^2=16 ∨ a^2=25 ∨ a^2=36 ∨
    a^2=49 ∨ a^2=64 ∨ a^2=81 := by
  have l : -9 ≤ a := by nlinarith
  have r : a ≤ 9 := by nlinarith
  interval_cases a <;> norm_num

theorem possibilities {s t : ℤ} (h : s^2+t^2 = 90) :
    (s,t) ∈ ([(9,3),(9,-3),(-9,3),(-9,-3),(3,9),(3,-9),(-3,9),(-3,-9)] : List (ℤ × ℤ)) := by
  have a := small_squares s (by nlinarith)
  have b := small_squares t (by nlinarith)
  have ht : (s^2=9^2 ∧ t^2=3^2) ∨ (s^2=3^2 ∧ t^2=9^2) := by
    norm_num
    omega
  simp only [sq_eq_sq_iff_eq_or_eq_neg] at ht
  clear a b h
  rcases ht with ⟨hs,ht⟩|⟨hs,ht⟩ <;> rcases hs with rfl|rfl <;> rcases ht with rfl|rfl <;> decide

theorem axis_pair {v : V} (dv : Dyadic v) (on : onCircle v) :
    ∃ s t : ℤ, s^2+t^2 = 90 ∧ v = atXY ((s:ℝ)/3) ((t:ℝ)/3) := by
  obtain ⟨n,x,_,z,hx,_,hz⟩ := dv
  let a : ℤ := 27*2^n - 8*x - 2*z
  let b : ℤ := 6*z - 3*2^n
  have ha : (a:ℝ) = 3 * X v * 2^n := by
    unfold a X
    push_cast
    rw [← hx,← hz]
    ring
  have hb : (b:ℝ) = 3 * Y v * 2^n := by
    unfold b Y
    push_cast
    rw [← hz]
    ring
  have e : (a:ℝ)^2+(b:ℝ)^2 = 90*((2:ℝ)^n)^2 := by
    rw [ha,hb]
    linear_combination 9 * ((2:ℝ)^n)^2 * coordinates on
  obtain ⟨s,t,hs,ht,r⟩ := descend n a b (by exact_mod_cast e)
  have ax : X v = (s:ℝ)/3 := by
    rw [hs] at ha
    push_cast at ha
    apply mul_right_cancel₀ (show (2:ℝ)^n ≠ 0 by positivity)
    linarith
  have ay : Y v = (t:ℝ)/3 := by
    rw [ht] at hb
    push_cast at hb
    apply mul_right_cancel₀ (show (2:ℝ)^n ≠ 0 by positivity)
    linarith
  exact ⟨s,t,r,by rw [← ax,← ay,back ((plane_iff v).mpr on.1)]⟩

theorem classify {v : V} (dv : Dyadic v) (on : onCircle v) :
    ∃ p ∈ points, velocity p = v := by
  obtain ⟨s,t,e,rfl⟩ := axis_pair dv on
  have mem := possibilities e
  simp only [List.mem_cons,List.not_mem_nil,Prod.mk.injEq] at mem
  rcases mem with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|h
  · refine ⟨(8,8,4),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(9,9,0),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(17,-1,4),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(18,0,0),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(10,4,8),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(13,7,-4),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(13,1,8),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · refine ⟨(16,4,-4),by decide,?_⟩
    ext i
    fin_cases i <;> norm_num [velocity,atXY]
  · contradiction

theorem circle_rows {p : Row} (hp : p ∈ points) :
    Dyadic (velocity p) ∧ onCircle (velocity p) ∧ 0 < (velocity p) 0 := by
  constructor
  · refine ⟨2,p.1,p.2.1,p.2.2,?_⟩
    norm_num [velocity]
  simp only [points,List.mem_cons,List.not_mem_nil] at hp
  rcases hp with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|h
  all_goals try contradiction
  all_goals
    constructor
    · apply (exact_on_plane _ (by norm_num [InPlane,velocity])).mp
      norm_num [CircleOnly,lastX,velocity]
    · norm_num [velocity]

theorem distinct {p q : Row} (h : velocity p = velocity q) : p=q := by
  have atIndex (i : Fin 3) := congrArg (fun v : V => v i) h
  have a := atIndex 0
  have b := atIndex 1
  have c := atIndex 2
  norm_num [velocity] at a b c
  exact Prod.ext a (Prod.ext b c)

theorem rows_iff (v : V) :
    (Dyadic v ∧ onCircle v) ↔ ∃ p ∈ points, velocity p = v := by
  constructor
  · exact fun h => classify h.1 h.2
  · rintro ⟨p,hp,rfl⟩
    exact ⟨(circle_rows hp).1,(circle_rows hp).2.1⟩

theorem tags (p : Row) (sy sz : Bool) :
    (p,sy,sz) ∈ tickets ↔ p ∈ points ∧ bitsOK p sy sz := by
  constructor
  · intro h
    simp only [tickets,List.mem_cons,List.not_mem_nil,Prod.mk.injEq] at h
    rcases h with ⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩|h
    all_goals first | contradiction | simp [points,bitsOK]
  · rintro ⟨hp,ok⟩
    simp only [points,List.mem_cons,List.not_mem_nil] at hp
    rcases hp with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|h
    all_goals cases sy <;> cases sz <;> simp [bitsOK,tickets] at *

/-- The entire claim for a deterministic function with no other input.
    None can denote a nonfinite answer or a failed run. -/
def Satisfies (f : V → Bool → Bool → Option ℝ) : Prop :=
  ∀ v, Dyadic v → onCircle v → ∀ sy sz : Bool, (sy = true → v 1 = 0) →
    (sz = true → v 2 = 0) → f v sy sz = some (lastX v)

def Reads (f : V → Bool → Bool → Option ℝ) (c : Ticket) :=
  f (velocity c.1) c.2.1 c.2.2 = some (lastX (velocity c.1))

theorem all_twelve (f : V → Bool → Bool → Option ℝ) :
    Satisfies f ↔ ∀ c ∈ tickets, Reads f c := by
  constructor
  · rintro h ⟨p,y,z⟩ mem
    obtain ⟨hp,a,b⟩ := (tags p y z).mp mem
    obtain ⟨d,r,_⟩ := circle_rows hp
    exact h _ d r y z (by simpa [velocity] using a) (by simpa [velocity] using b)
  · intro h v d e y z a b
    obtain ⟨p,hp,rfl⟩ := classify d e
    exact h (p,y,z) ((tags p y z).mpr ⟨hp,(by simpa [velocity] using a),(by simpa [velocity] using b)⟩)

/-- Each one of the twelve tests matters for an unrestricted deterministic
    interface. This is a worst-case necessity, not a lower bound for every
    smaller language of proposed programs. -/
theorem omitted_case (c : Ticket) (hc : c ∈ tickets) :
    ∃ f : V → Bool → Bool → Option ℝ,
      ¬ Satisfies f ∧ ∀ d, d ≠ c → Reads f d := by
  classical
  let f (v : V) (y z : Bool) : Option ℝ :=
    if velocity c.1 = v ∧ c.2.1 = y ∧ c.2.2 = z then none else some (lastX v)
  refine ⟨f,?_,?_⟩
  · intro ok
    have e := (all_twelve f).mp ok c hc
    simp [Reads,f] at e
  · intro d hd
    have h : ¬ (velocity c.1 = velocity d.1 ∧ c.2.1 = d.2.1 ∧ c.2.2 = d.2.2) := by
      rintro ⟨a,b,k⟩
      exact hd (Prod.ext (distinct a) (Prod.ext b k)).symm
    exact ite_eq_right h

/-- An entire program must agree with this observation function on these
    calls before we can apply the replay. This is an explicit hypothesis. -/
theorem transfers (live saved : V → Bool → Bool → Option ℝ)
    (same : ∀ c ∈ tickets, live (velocity c.1) c.2.1 c.2.2 =
                          saved (velocity c.1) c.2.1 c.2.2) :
    Satisfies live ↔ Satisfies saved := by
  rw [all_twelve,all_twelve]
  constructor <;> intro h c hc
  · unfold Reads
    rw [← same c hc]
    exact h c hc
  · unfold Reads
    rw [same c hc]
    exact h c hc

/-- A finite binary value in integer units of the least positive spacing.
    For binary64 the unit is 2^(-1074). Finite significands and shifted
    exponents produce a subset of this lattice. -/
def Grid (step x : ℝ) := ∃ k : ℤ, x = k * step

theorem grid_from_parts (step : ℝ) (m : ℤ) (e : ℕ) :
    Grid step ((m:ℝ) * 2^e * step) := by
  exact ⟨m*2^e,by push_cast; rfl⟩

def tiny (step : ℝ) : V := !₂[step,9/2,-2*step]

theorem tiny_plane (step : ℝ) : InPlane (tiny step) := by
  norm_num [tiny,InPlane]

theorem half_missing {step : ℝ} (pos : 0 < step) :
    ¬ Grid step (lastX (tiny step)) := by
  rintro ⟨k,h⟩
  change step / 2 = (k:ℝ) * step at h
  have e : (2:ℝ)*k = 1 := by
    apply mul_right_cancel₀ pos.ne'
    linarith
  have impossible : 2*k = (1:ℤ) := by exact_mod_cast e
  omega

theorem no_exact_plane {step : ℝ} (pos : 0 < step) (f : V → ℝ)
    (format : Grid step (f (tiny step))) :
    ¬ (∀ v, InPlane v → f v = lastX v) := by
  intro h
  rw [h _ (tiny_plane step)] at format
  exact half_missing pos format

theorem no_exact_space {step : ℝ} (pos : 0 < step) (f : V → ℝ)
    (format : Grid step (f (tiny step))) :
    ¬ (∀ v, f v = lastX v) :=
  fun h => no_exact_plane pos f format (fun v _ => h v)

theorem binary64_boundary :
    InPlane (tiny (1/2^1074)) ∧ ¬ Grid (1/2^1074) (lastX (tiny (1/2^1074))) :=
  ⟨tiny_plane _,half_missing (by positivity)⟩

end WindowBridge.BinaryCircle
