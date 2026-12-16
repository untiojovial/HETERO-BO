import HeteroBO.ImportanceIdentity

/-!
# Theorem 6: truncated certification

Write `a = E_P[D] = L + E_P[D · 1{M > d}]` with `L = E_P[D · 1{M ≤ d}] = E_Q[D W 1{M ≤ d}]` (Theorem 5
applied to `D · 1{M ≤ d}`), and `x = P(M > d) = E_Q[W^{(d)} 1{M > d}]` (Theorem 5 applied to the process
stopped just before the `(d+1)`-th shared revelation, whose occurrence is predictable; `EQW` with
`stop`).  Since `0 ≤ D ≤ 1`, `L ≤ a ≤ L + x` and `U - L = x`.  The algebraic sandwich is proved here;
the two identities are instances of `change_of_measure`.
-/

namespace HeteroBO

theorem truncation_sandwich (a L e x : ℝ) (ha : a = L + e) (he0 : 0 ≤ e) (hex : e ≤ x) :
    L ≤ a ∧ a ≤ L + x ∧ (L + x) - L = x := by
  refine ⟨by linarith, by linarith, by ring⟩

/-- `E_P[D 1{M > d}] ∈ [0, P(M > d)]` for an indicator-valued harm, at the level of finite sums. -/
theorem harm_tail_le {ι : Type*} (s : Finset ι) (p D : ι → ℝ) (big : ι → Prop) [DecidablePred big]
    (hp : ∀ i ∈ s, 0 ≤ p i) (hD : ∀ i ∈ s, 0 ≤ D i ∧ D i ≤ 1) :
    0 ≤ ∑ i ∈ s, p i * D i * (if big i then 1 else 0) ∧
      ∑ i ∈ s, p i * D i * (if big i then 1 else 0) ≤ ∑ i ∈ s, p i * (if big i then 1 else 0) := by
  constructor
  · apply Finset.sum_nonneg; intro i hi
    have := hD i hi
    apply mul_nonneg (mul_nonneg (hp i hi) this.1); split_ifs <;> norm_num
  · apply Finset.sum_le_sum; intro i hi
    have := hD i hi
    split_ifs
    · nlinarith [hp i hi]
    · simp

end HeteroBO
