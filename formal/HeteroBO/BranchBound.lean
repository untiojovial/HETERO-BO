import HeteroBO.Basic

/-!
# Section 13.1: soundness of the branch-and-bound upper bound

`F(m) = ∑_i c_i ∏_t w_{i t}(m_t)` with non-negative `c` and `w`.  For a set `S` of fixed coordinates
and any `m` agreeing with the partial assignment on `S`,
`F(m) ≤ U(m_S) = ∑_i c_i ∏_t (if t ∈ S then w_{i t}(m_t) else max (w_{i t} false) (w_{i t} true))`.
-/

open Finset BigOperators

namespace HeteroBO

variable {n q : ℕ}

noncomputable def objective (c : Fin n → ℝ) (w : Fin n → Fin q → Bool → ℝ) (m : Fin q → Bool) : ℝ :=
  ∑ i, c i * ∏ t, w i t (m t)

noncomputable def partialBound (c : Fin n → ℝ) (w : Fin n → Fin q → Bool → ℝ) (S : Finset (Fin q))
    (m : Fin q → Bool) : ℝ :=
  ∑ i, c i * ∏ t, (if t ∈ S then w i t (m t) else max (w i t false) (w i t true))

theorem objective_le_partialBound (c : Fin n → ℝ) (w : Fin n → Fin q → Bool → ℝ)
    (hc : ∀ i, 0 ≤ c i) (hw : ∀ i t b, 0 ≤ w i t b) (S : Finset (Fin q)) (m : Fin q → Bool) :
    objective c w m ≤ partialBound c w S m := by
  unfold objective partialBound
  apply Finset.sum_le_sum
  intro i _
  apply mul_le_mul_of_nonneg_left _ (hc i)
  apply Finset.prod_le_prod
  · intro t _; exact hw i t (m t)
  · intro t _
    split_ifs
    · exact le_refl _
    · cases m t
      · exact le_max_left _ _
      · exact le_max_right _ _

/-- With every coordinate fixed, the bound is exact. -/
theorem partialBound_univ (c : Fin n → ℝ) (w : Fin n → Fin q → Bool → ℝ) (m : Fin q → Bool) :
    partialBound c w Finset.univ m = objective c w m := by
  unfold partialBound objective
  simp

/-- Any completion `m'` of the assignment on `S` is bounded by the bound of the node. -/
theorem completion_le (c : Fin n → ℝ) (w : Fin n → Fin q → Bool → ℝ)
    (hc : ∀ i, 0 ≤ c i) (hw : ∀ i t b, 0 ≤ w i t b) (S : Finset (Fin q)) (m m' : Fin q → Bool)
    (hagree : ∀ t ∈ S, m' t = m t) : objective c w m' ≤ partialBound c w S m := by
  have h := objective_le_partialBound c w hc hw S m'
  have : partialBound c w S m' = partialBound c w S m := by
    unfold partialBound
    apply Finset.sum_congr rfl; intro i _; congr 1
    apply Finset.prod_congr rfl; intro t _
    split_ifs with ht
    · rw [hagree t ht]
    · rfl
  linarith

end HeteroBO
