import HeteroBO.Basic

/-!
# Definitions

A mask on `q` influential revelations is represented by the finite set `S : Finset (Fin q)` of kept
slots (`m_t = 1` iff `t ∈ S`).  Coins are independent with `P(M_t = 1) = ρ t`.
-/

open Finset BigOperators

namespace HeteroBO

variable {q : ℕ}

/-- Probability of the mask `S` under independent coins with keep probabilities `ρ`. -/
noncomputable def maskProb (ρ : Fin q → ℝ) (S : Finset (Fin q)) : ℝ :=
  ∏ t, if t ∈ S then ρ t else 1 - ρ t

/-- Heterogeneous harm `H(ρ) = ∑_S a_S P(M = S)` (Theorem 1). -/
noncomputable def harm (a : Finset (Fin q) → ℝ) (ρ : Fin q → ℝ) : ℝ :=
  ∑ S, a S * maskProb ρ S

/-- The unit cube `[0,1]^q`. -/
def cube (q : ℕ) : Set (Fin q → ℝ) := {ρ | ∀ t, 0 ≤ ρ t ∧ ρ t ≤ 1}

/-- The vertex of the cube that corresponds to the mask `S`. -/
noncomputable def vertex (S : Finset (Fin q)) : Fin q → ℝ := fun t => if t ∈ S then 1 else 0

lemma maskProb_nonneg {ρ : Fin q → ℝ} (hρ : ρ ∈ cube q) (S : Finset (Fin q)) : 0 ≤ maskProb ρ S := by
  unfold maskProb
  apply Finset.prod_nonneg
  intro t _
  split_ifs
  · exact (hρ t).1
  · linarith [(hρ t).2]

/-- The mask probabilities sum to one. -/
lemma sum_maskProb (ρ : Fin q → ℝ) : ∑ S, maskProb ρ S = 1 := by
  have h := Finset.prod_add (fun t => ρ t) (fun t => 1 - ρ t) (Finset.univ : Finset (Fin q))
  have h1 : ∏ t : Fin q, (ρ t + (1 - ρ t)) = 1 := by simp
  have key : ∑ S, maskProb ρ S =
      ∑ S ∈ (Finset.univ : Finset (Fin q)).powerset, (∏ i ∈ S, ρ i) * ∏ i ∈ Finset.univ \ S, (1 - ρ i) := by
    rw [Finset.powerset_univ]
    apply Finset.sum_congr rfl
    intro S _
    unfold maskProb
    rw [Finset.prod_ite]
    congr 1
    · apply Finset.prod_congr
      · ext t; simp
      · intro _ _; rfl
    · apply Finset.prod_congr
      · ext t; simp
      · intro _ _; rfl
  rw [key, ← h, h1]

end HeteroBO
