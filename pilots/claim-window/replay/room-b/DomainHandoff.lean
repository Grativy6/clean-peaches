import Mathlib.Data.Set.Function
import Mathlib.Basic.Real.Basic

/- A recipient names the inputs needed before evaluating a delivery.
   There is no assumption on how either domain was obtained.
   The results use total functions and exact pointwise equality. -/
namespace ClaimWindow.Handoff

variable {X Y : Type*}

/-- Two functions can differ at exactly one omitted input. -/
theorem separator {a b : Y} (different : a ≠ b) (x : X) :
    ∃ f g : X → Y, f x = a ∧ g x = b ∧ ∀ z, f z = g z ↔ z ≠ x := by
  classical
  refine ⟨fun _ => a, fun z => if z = x then b else a, rfl, ite_eq_left rfl, ?_⟩
  intro z
  by_cases h : z = x <;> simp [h, different]

/-- From checked agreement alone, a guarantee for *all* pairs
    is exactly containment of the recipient's domain. -/
theorem transfer_iff [Nontrivial Y] (checked needed : Set X) :
    (∀ f g : X → Y, Set.EqOn f g checked → Set.EqOn f g needed) ↔
      needed ⊆ checked := by
  constructor
  · intro pass x hx
    obtain ⟨a, b, ne⟩ := exists_pair_ne Y
    obtain ⟨f, g, hf, hg, eq⟩ := separator ne x
    by_contra miss
    have old : Set.EqOn f g checked := by
      intro z hz
      exact (eq z).mpr (fun e => miss (e ▸ hz))
    exact ne (hf.symm.trans ((pass f g old hx).trans hg))
  exact fun sub _ _ old => old.mono sub

/-- Integration entry point for arbitrary real-valued functions. -/
theorem real_transfer_iff (checked needed : Set X) :
    (∀ f g : X → ℝ, Set.EqOn f g checked → Set.EqOn f g needed) ↔
      needed ⊆ checked :=
  transfer_iff checked needed

/-- A known pair may have a larger agreement set. -/
theorem pair_iff (f g : X → Y) (needed : Set X) :
    Set.EqOn f g needed ↔ needed ⊆ {x | f x = g x} := Iff.rfl

/-- For a specific pair with agreement already established,
    exactly the uncovered inputs remain to be checked. -/
theorem remainder_iff {f g : X → Y} {checked : Set X} (needed : Set X)
    (old : Set.EqOn f g checked) :
    Set.EqOn f g needed ↔ Set.EqOn f g (needed \ checked) := by
  constructor
  · exact fun h => h.mono (fun _ m => m.1)
  intro extra x hx
  by_cases h : x ∈ checked
  · exact old h
  exact extra ⟨hx, h⟩

end ClaimWindow.Handoff
