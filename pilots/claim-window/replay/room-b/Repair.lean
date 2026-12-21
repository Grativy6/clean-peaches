import DomainHandoff

/- The requester can keep the original function fixed throughout.
   A single alternative differs at all and only unchecked arguments.
   No finite enumeration, metric or regularity is assumed. -/
noncomputable section
namespace ClaimWindow.Handoff

variable {X Y : Type*}

/-- This delivery agrees with the reference exactly on the named domain. -/
def outside (reference : X → ℝ) (checked : Set X) (x : X) : ℝ := by
  classical
  exact if x ∈ checked then reference x else reference x + 1

theorem outside_iff (reference : X → ℝ) (checked : Set X) (x : X) :
    outside reference checked x = reference x ↔ x ∈ checked := by
  classical
  by_cases h : x ∈ checked <;> simp [outside, h]

theorem fixed_iff (reference : X → ℝ) (checked needed : Set X) :
    (∀ returned : X → ℝ, Set.EqOn returned reference checked →
      Set.EqOn returned reference needed) ↔ needed ⊆ checked := by
  constructor
  · intro all x hx
    have same : Set.EqOn (outside reference checked) reference checked :=
      fun {z} hz => (outside_iff _ _ z).mpr hz
    exact (outside_iff _ _ x).mp (all _ same hx)
  exact fun s _ old => old.mono s

/-- Two requests admit exactly the same possible deliveries only
    when they require the same inputs, for an unrestricted supplier. -/
theorem same_promise_iff (reference : X → ℝ) (first second : Set X) :
    (∀ returned : X → ℝ, Set.EqOn returned reference first ↔
      Set.EqOn returned reference second) ↔ first = second := by
  constructor
  · intro eq
    exact Set.Subset.antisymm
      ((fixed_iff reference second first).mp (fun g => (eq g).mpr))
      ((fixed_iff reference first second).mp (fun g => (eq g).mp))
  rintro rfl g
  rfl

/-- Extra checks repair a handoff for all possible deliveries exactly
    when they include every still-needed input. -/
theorem repair_iff (reference : X → ℝ) (checked needed extra : Set X) :
    (∀ returned : X → ℝ, Set.EqOn returned reference checked →
      Set.EqOn returned reference extra → Set.EqOn returned reference needed) ↔
      needed \ checked ⊆ extra := by
  constructor
  · intro all x hx
    have covers : needed ⊆ checked ∪ extra :=
      (fixed_iff reference _ _).mp (fun g h =>
        all g (h.mono Set.subset_union_left) (h.mono Set.subset_union_right))
    exact (covers hx.1).resolve_left hx.2
  intro enough g h k
  exact (remainder_iff needed h).mpr (k.mono enough)

/-- A caller may transform its raw input before calling the formula.
    Only the arguments passed to the formula have to be covered. -/
theorem caller_iff (reference : X → ℝ) (checked : Set X) (use : Y → X) (raw : Set Y) :
    (∀ returned : X → ℝ, Set.EqOn returned reference checked →
      Set.EqOn (returned ∘ use) (reference ∘ use) raw) ↔
      ∀ y ∈ raw, use y ∈ checked := by
  constructor
  · intro all y hy
    exact (outside_iff reference checked (use y)).mp
      (all (outside reference checked) (fun {x} hx => (outside_iff _ _ x).mpr hx) hy)
  exact fun maps _ h _ hy => h (maps _ hy)

/-- The nontrivial-output hypothesis in transfer_iff matters. -/
theorem trivial_output [Subsingleton Y] (checked needed : Set X) :
    ∀ f g : X → Y, Set.EqOn f g checked → Set.EqOn f g needed :=
  fun _ _ _ _ _ => Subsingleton.elim _ _

end ClaimWindow.Handoff
