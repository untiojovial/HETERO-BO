import HeteroBO.Basic

/-!
# The crossing bound (Section 7.1)

Finite version.  `π` is a probability vector on a finite sample space `Ω`; `A B : Ω → ℝ` are the two
costs.  `p = P(B > A + δ)` under `π`, and `p₀ = P(B' > A + δ)` for an independent copy `B'` of `B`
(i.e. under the product of the marginals).  Then `p² ≤ 2 p₀` and `p ≤ √(2 p₀)`.

In the coupled-optimizer model, conditionally on the common prefix `U = u`, every mask yields such a
`π` with the mask-invariant marginals, and the product of marginals is the law under full refresh, so
`p₀(u)` is the full-refresh harm (docs/MATH_PHASE1_2.md, Proposition 7.1).  `mixture_bound` then gives
`∑_u w_u p_u ≤ √(2 ∑_u w_u p₀_u)`.
-/

open Finset BigOperators

namespace HeteroBO

variable {Ω : Type*} [Fintype Ω]

/-- The deterministic core: two harms force a crossed harm. -/
lemma crossing {a₁ b₁ a₂ b₂ δ : ℝ} (h₁ : b₁ > a₁ + δ) (h₂ : b₂ > a₂ + δ) :
    b₁ > a₂ + δ ∨ b₂ > a₁ + δ := by
  by_contra h
  push_neg at h
  linarith [h.1, h.2]

noncomputable def harmProb (π : Ω → ℝ) (A B : Ω → ℝ) (δ : ℝ) : ℝ :=
  ∑ ω, π ω * (if B ω > A ω + δ then 1 else 0)

noncomputable def indepHarm (π : Ω → ℝ) (A B : Ω → ℝ) (δ : ℝ) : ℝ :=
  ∑ ω, ∑ ω', π ω * π ω' * (if B ω > A ω' + δ then 1 else 0)

theorem crossing_sq (π : Ω → ℝ) (hπ : ∀ ω, 0 ≤ π ω) (A B : Ω → ℝ) (δ : ℝ) :
    harmProb π A B δ ^ 2 ≤ 2 * indepHarm π A B δ := by
  unfold harmProb indepHarm
  rw [sq, Finset.sum_mul_sum]
  have key : ∀ ω ω', π ω * (if B ω > A ω + δ then (1:ℝ) else 0) * (π ω' * (if B ω' > A ω' + δ then 1 else 0))
      ≤ π ω * π ω' * (if B ω > A ω' + δ then 1 else 0) + π ω' * π ω * (if B ω' > A ω + δ then 1 else 0) := by
    intro ω ω'
    have hp : 0 ≤ π ω * π ω' := mul_nonneg (hπ ω) (hπ ω')
    by_cases h1 : B ω > A ω + δ <;> by_cases h2 : B ω' > A ω' + δ
    · rcases crossing h1 h2 with h | h
      · simp only [h1, h2, h, if_true]
        have : 0 ≤ π ω' * π ω * (if B ω' > A ω + δ then (1:ℝ) else 0) := by
          apply mul_nonneg (mul_nonneg (hπ ω') (hπ ω)); split_ifs <;> norm_num
        nlinarith
      · simp only [h1, h2, h, if_true]
        have : 0 ≤ π ω * π ω' * (if B ω > A ω' + δ then (1:ℝ) else 0) := by
          apply mul_nonneg hp; split_ifs <;> norm_num
        nlinarith
    all_goals
      simp only [h1, h2, if_false, mul_zero, zero_mul]
      apply add_nonneg
      · apply mul_nonneg hp; split_ifs <;> norm_num
      · apply mul_nonneg (mul_nonneg (hπ ω') (hπ ω)); split_ifs <;> norm_num
  calc ∑ ω, ∑ ω', π ω * (if B ω > A ω + δ then (1:ℝ) else 0) * (π ω' * (if B ω' > A ω' + δ then 1 else 0))
      ≤ ∑ ω, ∑ ω', (π ω * π ω' * (if B ω > A ω' + δ then 1 else 0) +
          π ω' * π ω * (if B ω' > A ω + δ then 1 else 0)) :=
        Finset.sum_le_sum fun ω _ => Finset.sum_le_sum fun ω' _ => key ω ω'
    _ = 2 * ∑ ω, ∑ ω', π ω * π ω' * (if B ω > A ω' + δ then 1 else 0) := by
        simp only [Finset.sum_add_distrib]
        rw [Finset.sum_comm (f := fun ω ω' => π ω' * π ω * (if B ω' > A ω + δ then (1:ℝ) else 0))]
        ring

theorem crossing_sqrt (π : Ω → ℝ) (hπ : ∀ ω, 0 ≤ π ω) (A B : Ω → ℝ) (δ : ℝ) :
    harmProb π A B δ ≤ Real.sqrt (2 * indepHarm π A B δ) := by
  apply Real.le_sqrt_of_sq_le
  exact crossing_sq π hπ A B δ

/-- If independent copies never harm, no coupling does: this is why the algebraic example of
Section 5.2 (`p₀ = 0`, `max H = 1`) is not realizable as a cost comparison. -/
theorem harm_zero_of_indep_zero (π : Ω → ℝ) (hπ : ∀ ω, 0 ≤ π ω) (A B : Ω → ℝ) (δ : ℝ)
    (h0 : indepHarm π A B δ = 0) : harmProb π A B δ = 0 := by
  have h1 := crossing_sq π hπ A B δ
  rw [h0, mul_zero] at h1
  have h2 : 0 ≤ harmProb π A B δ := by
    unfold harmProb
    exact Finset.sum_nonneg fun ω _ => mul_nonneg (hπ ω) (by split_ifs <;> norm_num)
  nlinarith [sq_nonneg (harmProb π A B δ)]

/-- Mixing over the common information (Jensen / Cauchy–Schwarz): if `p_u ≤ √(2 p₀_u)` for every `u`
and `w` is a probability vector, then `∑ w_u p_u ≤ √(2 ∑ w_u p₀_u)`. -/
theorem mixture_bound {ι : Type*} (s : Finset ι) (w p p0 : ι → ℝ) (hw : ∀ i ∈ s, 0 ≤ w i)
    (hsum : ∑ i ∈ s, w i = 1) (hp0 : ∀ i ∈ s, 0 ≤ p0 i) (hp : ∀ i ∈ s, p i ≤ Real.sqrt (2 * p0 i)) :
    ∑ i ∈ s, w i * p i ≤ Real.sqrt (2 * ∑ i ∈ s, w i * p0 i) := by
  have step : ∑ i ∈ s, w i * p i ≤ ∑ i ∈ s, Real.sqrt (w i) * Real.sqrt (w i * (2 * p0 i)) := by
    apply Finset.sum_le_sum
    intro i hi
    rw [← Real.sqrt_mul (hw i hi), ← mul_assoc, Real.sqrt_mul (mul_self_nonneg _), Real.sqrt_mul_self (hw i hi)]
    exact mul_le_mul_of_nonneg_left (hp i hi) (hw i hi)
  refine step.trans ?_
  apply Real.le_sqrt_of_sq_le
  calc (∑ i ∈ s, Real.sqrt (w i) * Real.sqrt (w i * (2 * p0 i))) ^ 2
      ≤ (∑ i ∈ s, Real.sqrt (w i) ^ 2) * ∑ i ∈ s, Real.sqrt (w i * (2 * p0 i)) ^ 2 :=
        Finset.sum_mul_sq_le_sq_mul_sq s _ _
    _ = (∑ i ∈ s, w i) * ∑ i ∈ s, w i * (2 * p0 i) := by
        congr 1
        · exact Finset.sum_congr rfl fun i hi => Real.sq_sqrt (hw i hi)
        · exact Finset.sum_congr rfl fun i hi =>
            Real.sq_sqrt (mul_nonneg (hw i hi) (mul_nonneg (by norm_num) (hp0 i hi)))
    _ = 2 * ∑ i ∈ s, w i * p0 i := by
        rw [hsum, one_mul, Finset.mul_sum]
        exact Finset.sum_congr rfl fun i _ => by ring

end HeteroBO
