import HeteroBO.DiagonalRestriction

/-!
# Proposition 4: what the scalar curve implies about `R_het`

Within one stratum of masks of size `k`, with coefficients in `[0,1]`:
`b_k ≤ max_{|S|=k} a_S` and every `a_S ≤ min(1, binom(q,k) b_k)`.
-/

open Finset BigOperators

namespace HeteroBO

variable {q : ℕ}

/-- Lower bound: the stratum mean does not exceed the stratum maximum. -/
theorem stratumMean_le {a : Finset (Fin q) → ℝ} {k : ℕ} (hk : k ≤ q) {c : ℝ}
    (hc : ∀ S ∈ (Finset.univ : Finset (Fin q)).powersetCard k, a S ≤ c) : stratumMean a k ≤ c := by
  unfold stratumMean stratumSum
  have hpos : (0 : ℝ) < q.choose k := by exact_mod_cast Nat.choose_pos hk
  rw [div_le_iff₀ hpos]
  have hcard : ((Finset.univ : Finset (Fin q)).powersetCard k).card = q.choose k := by
    rw [Finset.card_powersetCard, Finset.card_univ, Fintype.card_fin]
  calc ∑ S ∈ (Finset.univ : Finset (Fin q)).powersetCard k, a S
      ≤ ∑ S ∈ (Finset.univ : Finset (Fin q)).powersetCard k, c := Finset.sum_le_sum hc
    _ = c * q.choose k := by rw [Finset.sum_const, hcard, nsmul_eq_mul, mul_comm]

/-- Upper bound: a single non-negative coefficient is at most the stratum sum `binom(q,k) b_k`. -/
theorem coeff_le_stratumSum {a : Finset (Fin q) → ℝ} (ha : ∀ S, 0 ≤ a S) {S : Finset (Fin q)} :
    a S ≤ stratumSum a S.card := by
  unfold stratumSum
  apply Finset.single_le_sum (fun T _ => ha T)
  simp [Finset.mem_powersetCard]

theorem coeff_le_min {a : Finset (Fin q) → ℝ} (ha : ∀ S, 0 ≤ a S ∧ a S ≤ 1) (S : Finset (Fin q)) :
    a S ≤ min 1 ((q.choose S.card : ℝ) * stratumMean a S.card) := by
  have hk : S.card ≤ q := by simpa using Finset.card_le_univ S
  have hpos : (q.choose S.card : ℝ) ≠ 0 := by exact_mod_cast (Nat.choose_pos hk).ne'
  have : (q.choose S.card : ℝ) * stratumMean a S.card = stratumSum a S.card := by
    unfold stratumMean; field_simp
  rw [this]
  exact le_min (ha S).2 (coeff_le_stratumSum (fun T => (ha T).1))

end HeteroBO
