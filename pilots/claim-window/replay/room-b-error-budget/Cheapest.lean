import ReadingBounds

/- Elementary attainment for a finite nonnegative linear program.
   Move towards a cheaper solution until a coordinate first vanishes.
   Among the resulting minimal prices there is at most one per support. -/
noncomputable section
namespace ClaimWindow.Cheapest
open Finset

variable {I W : Type*} [Fintype I] [AddCommGroup W] [Module ℝ W]
variable {A : (I → ℝ) →ₗ[ℝ] W} {p : (I → ℝ) →ₗ[ℝ] ℝ} {v : W}

def live (x : I → ℝ) := univ.filter (fun i => 0 < x i)

def ok (A : (I → ℝ) →ₗ[ℝ] W) (v : W) (x : I → ℝ) := (∀ i, 0≤x i) ∧ A x=v

def best (A : (I → ℝ) →ₗ[ℝ] W) (p : (I → ℝ) →ₗ[ℝ] ℝ) (v : W) (x : I → ℝ) :=
  ok A v x ∧ ∀ y, ok A v y → live y ⊆ live x → p x ≤ p y

def floor (A : (I → ℝ) →ₗ[ℝ] W) (p : (I → ℝ) →ₗ[ℝ] ℝ) :=
  ∀ d, (∀ i, 0 ≤ d i) → A d=0 → 0 ≤ p d

theorem member {x : I → ℝ} {i : I} : i ∈ live x ↔ 0 < x i := by simp [live]

theorem shrink (h : floor A p) {x y : I → ℝ} (a : ok A v x) (b : ok A v y)
    (sub : live y ⊆ live x) (cheap : p y < p x) :
    ∃ z, ok A v z ∧ p z < p x ∧ live z ⊂ live x := by
  let d := y-x
  have ker : A d=0 := by rw [show d=y-x by rfl,map_sub,a.2,b.2,sub_self]
  have neg : p d<0 := by rw [show d=y-x by rfl,map_sub]; exact sub_neg.mpr cheap
  let falls := univ.filter fun i => d i<0
  have ne : falls.Nonempty := by
    by_contra empty
    apply (not_le.mpr neg)
    refine h d (fun i => le_of_not_gt (fun t => empty ?_)) ker
    exact ⟨i,mem_filter.mpr ⟨mem_univ _,t⟩⟩
  obtain ⟨k,hk,low⟩ := exists_min_image falls (fun i => x i / (-d i)) ne
  have down := (mem_filter.mp hk).2
  have dk : 0< -d k := neg_pos.mpr down
  have xk : 0<x k := by
    have b0 := b.1 k
    change y k - x k < 0 at down
    linarith only [b0,down]
  let t := x k/(-d k)
  have pos : 0<t := div_pos xk dk
  let z := x + t • d
  have each (i) : z i=x i+t*d i := rfl
  have zero : z k=0 := by
    have eq : t * (-d k)=x k := div_mul_cancel₀ _ dk.ne'
    rw [each]
    linarith only [eq]
  have nonnegative (i) : 0≤z i := by
    rw [each]
    rcases lt_or_ge (d i) 0 with f|g
    · have l : t≤x i/(-d i) := low i (mem_filter.mpr ⟨mem_univ _,f⟩)
      have := (le_div_iff₀ (neg_pos.mpr f)).mp l
      linarith only [this]
    exact add_nonneg (a.1 i) (mul_nonneg pos.le g)
  refine ⟨z,⟨nonnegative,?_⟩,?_,?_,?_⟩
  · simp [z,ker,a.2]
  · rw [show z=x+t • d by rfl,map_add,map_smul,smul_eq_mul]
    linarith only [mul_neg_of_pos_of_neg pos neg]
  · intro i h'
    by_contra out
    have xi := le_antisymm (not_lt.mp (fun s => out (member.mpr s))) (a.1 i)
    have yi := le_antisymm (not_lt.mp (fun s => out (sub (member.mpr s)))) (b.1 i)
    have z0 := member.mp h'
    simp [each, d, xi,yi] at z0
  intro bad
  exact (member.mp (bad (member.mpr xk))).ne' zero

theorem descend (h : floor A p) (x : I → ℝ) (a : ok A v x) :
    ∃ z, best A p v z ∧ p z ≤ p x := by
  by_cases b : best A p v x
  · exact ⟨x,b,le_rfl⟩
  rw [best,not_and] at b
  have c := b a
  push Not at c
  obtain ⟨y,q,g,lt⟩ := c
  obtain ⟨u,s,l,smaller⟩ := shrink h a q g lt
  obtain ⟨z,good,k⟩ := descend h u s
  exact ⟨z,good,k.trans l.le⟩
termination_by (live x).card
decreasing_by exact card_lt_card smaller

theorem minimum (h : floor A p) (x : I → ℝ) (a : ok A v x) :
    ∃ z, ok A v z ∧ ∀ y, ok A v y → p z ≤ p y := by
  classical
  let prices := p '' {u | best A p v u}
  have choose (k : prices) : ∃ u, best A p v u ∧ p u=k.val := k.property
  choose rep optimal charge using choose
  have inj : Function.Injective (fun i => live (rep i)) := by
    intro i j eq
    apply Subtype.ext
    rw [← charge i, ← charge j]
    exact le_antisymm ((optimal i).2 _ (optimal j).1 (le_of_eq eq.symm))
      ((optimal j).2 _ (optimal i).1 (le_of_eq eq))
  let : Finite prices := Finite.of_injective _ inj
  let : Fintype prices := Fintype.ofFinite _
  obtain ⟨w,g,_⟩ := descend h x a
  let t : prices := ⟨p w,w,g,rfl⟩
  obtain ⟨i,_,low⟩ := exists_min_image (univ : Finset prices) Subtype.val ⟨t,mem_univ _⟩
  refine ⟨rep i,(optimal i).1,fun y b => ?_⟩
  obtain ⟨z,q,c⟩ := descend h y b
  let j : prices := ⟨p z,z,q,rfl⟩
  rw [charge]
  exact (low j (mem_univ _)).trans c

end ClaimWindow.Cheapest
