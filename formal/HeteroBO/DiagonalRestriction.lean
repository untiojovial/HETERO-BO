import HeteroBO.Definitions

/-!
# Diagonal restriction (Section 5.1)

On the diagonal `ρ_t = r` the heterogeneous harm is the Bernstein polynomial whose coefficients are the
stratum means `b_k = binom(q,k)⁻¹ ∑_{|S| = k} a_S`.  The diagonal therefore only sees stratum sums.
-/

open Finset BigOperators

namespace HeteroBO

variable {q : ℕ}

/-- Stratum sum `∑_{|S| = k} a_S`. -/
noncomputable def stratumSum (a : Finset (Fin q) → ℝ) (k : ℕ) : ℝ :=
  ∑ S ∈ (Finset.univ : Finset (Fin q)).powersetCard k, a S

/-- Bernstein coefficient `b_k`. -/
noncomputable def stratumMean (a : Finset (Fin q) → ℝ) (k : ℕ) : ℝ :=
  stratumSum a k / (q.choose k)

lemma maskProb_const (r : ℝ) (S : Finset (Fin q)) :
    maskProb (fun _ => r) S = r ^ S.card * (1 - r) ^ (q - S.card) := by
  unfold maskProb
  rw [Finset.prod_ite]
  simp only [Finset.prod_const]
  congr 2
  · congr 1; ext t; simp
  · have : (Finset.univ.filter fun t : Fin q => t ∉ S) = Finset.univ \ S := by ext t; simp
    rw [this, Finset.card_sdiff (Finset.subset_univ S), Finset.card_univ, Fintype.card_fin]

/-- The diagonal depends on `a` only through the stratum sums. -/
theorem harm_diagonal_stratum (a : Finset (Fin q) → ℝ) (r : ℝ) :
    harm a (fun _ => r) =
      ∑ k ∈ Finset.range (q + 1), stratumSum a k * (r ^ k * (1 - r) ^ (q - k)) := by
  unfold harm stratumSum
  simp_rw [maskProb_const]
  rw [← Finset.sum_fiberwise_of_maps_to (s := Finset.univ) (t := Finset.range (q + 1))
      (g := fun S : Finset (Fin q) => S.card)]
  · apply Finset.sum_congr rfl
    intro k _
    rw [Finset.sum_mul]
    rw [Finset.powersetCard_eq_filter, Finset.powerset_univ]
    apply Finset.sum_congr rfl
    intro S hS
    simp only [Finset.mem_filter] at hS
    rw [hS.2]
  · intro S _
    simp only [Finset.mem_range]
    have := Finset.card_le_univ S
    rw [Fintype.card_fin] at this
    omega

/-- **Bernstein form of the diagonal**: `h(r) = ∑_k binom(q,k) r^k (1-r)^(q-k) b_k`. -/
theorem harm_diagonal_bernstein (a : Finset (Fin q) → ℝ) (r : ℝ) :
    harm a (fun _ => r) =
      ∑ k ∈ Finset.range (q + 1), (q.choose k : ℝ) * r ^ k * (1 - r) ^ (q - k) * stratumMean a k := by
  rw [harm_diagonal_stratum]
  apply Finset.sum_congr rfl
  intro k hk
  have hk' : k ≤ q := Nat.lt_succ_iff.mp (Finset.mem_range.mp hk)
  have hc : (q.choose k : ℝ) ≠ 0 := by
    exact_mod_cast (Nat.choose_pos hk').ne'
  unfold stratumMean
  field_simp
  ring

/-- Two coefficient families with equal stratum sums have identical diagonal curves. -/
theorem diagonal_eq_of_stratumSum_eq {a a' : Finset (Fin q) → ℝ}
    (h : ∀ k, stratumSum a k = stratumSum a' k) (r : ℝ) :
    harm a (fun _ => r) = harm a' (fun _ => r) := by
  rw [harm_diagonal_stratum, harm_diagonal_stratum]
  simp_rw [h]

end HeteroBO
