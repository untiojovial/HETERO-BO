import HeteroBO.CrossingBound

/-!
# Phase 2: identification under realizability

* `swap_pointwise` / `swap_identity`: for two copies `A₁ = C_A(X)`, `A₂ = C_A(Z)` and the candidate cost `B`
  under a mask `m` (reference `X`, fresh `Z`), `1{B > A₁+δ} + 1{B > A₂+δ} = 1{B > min+δ} + 1{B > max+δ}`.
  With the swap construction (`(Z, X)` has the law of `(X, Z)`; the complementary mask then reveals the same
  values), the left side has expectation `a_m + a_{m̄}`.
* `reverse_crossing`: `P(B' > A + δ) ≤ P(A' > A) + P(B' > A' + δ)` for independent copies; hence every mask
  risk satisfies `a_m ≥ p₀ - P(A' > A)` (and `P(A' > A) = (1 - τ_A)/2`).
-/

open Finset BigOperators

namespace HeteroBO

lemma swap_pointwise (a₁ a₂ b δ : ℝ) :
    (if b > a₁ + δ then (1:ℝ) else 0) + (if b > a₂ + δ then 1 else 0) =
      (if b > min a₁ a₂ + δ then 1 else 0) + (if b > max a₁ a₂ + δ then 1 else 0) := by
  rcases le_total a₁ a₂ with h | h
  · rw [min_eq_left h, max_eq_right h]
  · rw [min_eq_right h, max_eq_left h, add_comm]

theorem swap_identity {Ω : Type*} [Fintype Ω] (π : Ω → ℝ) (A₁ A₂ B : Ω → ℝ) (δ : ℝ) :
    harmProb π A₁ B δ + harmProb π A₂ B δ =
      harmProb π (fun ω => min (A₁ ω) (A₂ ω)) B δ + harmProb π (fun ω => max (A₁ ω) (A₂ ω)) B δ := by
  unfold harmProb
  rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro ω _
  rw [← mul_add, ← mul_add, swap_pointwise]

lemma reverse_crossing_pointwise {a a' b' δ : ℝ} (h : b' > a + δ) : a' > a ∨ b' > a' + δ := by
  by_contra hc
  push_neg at hc
  linarith [hc.1, hc.2]

/-- Finite version: with `(A', B')` an independent copy of `(A, B)` (law `π ⊗ π`),
`P(B' > A + δ) ≤ P(A' > A) + P(B' > A' + δ)`. -/
theorem reverse_crossing {Ω : Type*} [Fintype Ω] (π : Ω → ℝ) (hπ : ∀ ω, 0 ≤ π ω) (hsum : ∑ ω, π ω = 1)
    (A B : Ω → ℝ) (δ : ℝ) :
    indepHarm π A B δ ≤
      (∑ ω, ∑ ω', π ω * π ω' * (if A ω' > A ω then 1 else 0)) + harmProb π A B δ := by
  unfold indepHarm harmProb
  have key : ∀ ω ω', π ω' * π ω * (if B ω' > A ω + δ then (1:ℝ) else 0) ≤
      π ω' * π ω * (if A ω' > A ω then 1 else 0) + π ω' * π ω * (if B ω' > A ω' + δ then 1 else 0) := by
    intro ω ω'
    have hp : 0 ≤ π ω' * π ω := mul_nonneg (hπ ω') (hπ ω)
    by_cases h : B ω' > A ω + δ
    · rcases reverse_crossing_pointwise (a' := A ω') h with h1 | h1
      · simp only [h, h1, if_true]
        have : 0 ≤ π ω' * π ω * (if B ω' > A ω' + δ then (1:ℝ) else 0) := by
          apply mul_nonneg hp; split_ifs <;> norm_num
        linarith
      · simp only [h, h1, if_true]
        have : 0 ≤ π ω' * π ω * (if A ω' > A ω then (1:ℝ) else 0) := by
          apply mul_nonneg hp; split_ifs <;> norm_num
        linarith
    · simp only [h, if_false, mul_zero]
      apply add_nonneg <;> (apply mul_nonneg hp; split_ifs <;> norm_num)
  calc ∑ ω, ∑ ω', π ω * π ω' * (if B ω > A ω' + δ then (1:ℝ) else 0)
      = ∑ ω, ∑ ω', π ω' * π ω * (if B ω' > A ω + δ then (1:ℝ) else 0) := by
        rw [Finset.sum_comm]
    _ ≤ ∑ ω, ∑ ω', (π ω' * π ω * (if A ω' > A ω then 1 else 0) +
          π ω' * π ω * (if B ω' > A ω' + δ then 1 else 0)) :=
        Finset.sum_le_sum fun ω _ => Finset.sum_le_sum fun ω' _ => key ω ω'
    _ = (∑ ω, ∑ ω', π ω * π ω' * (if A ω' > A ω then 1 else 0)) +
          ∑ ω', π ω' * (if B ω' > A ω' + δ then 1 else 0) := by
        simp only [Finset.sum_add_distrib]
        congr 1
        · apply Finset.sum_congr rfl; intro ω _; apply Finset.sum_congr rfl; intro ω' _; ring
        · rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro ω' _
          rw [← Finset.sum_mul, ← Finset.mul_sum, hsum]; ring

/-- **Asymmetry core (q = 2, binary costs).**  `α(x₀) = P(B = 1 | reference value x₀ at slot 0, slot 1 fresh)`
and `β(x₁) = P(B = 1 | slot 0 fresh, reference value x₁ at slot 1)` depend on disjoint, independent reference
coordinates; `A` is the reference cost (`true` = 1).  Then
`P(B=1) - a₁₀ + a₀₁ = E[α 1{A=1}] + E[β 1{A=0}] ≥ E[α] E[β] = P(B=1)²`, i.e. `a₁₀ - a₀₁ ≤ r (1 - r)`. -/
theorem asymmetry_core {Ω₀ Ω₁ : Type*} [Fintype Ω₀] [Fintype Ω₁] (p₀ : Ω₀ → ℝ) (p₁ : Ω₁ → ℝ)
    (hp₀ : ∀ x, 0 ≤ p₀ x) (hp₁ : ∀ y, 0 ≤ p₁ y) (α : Ω₀ → ℝ) (β : Ω₁ → ℝ)
    (hα : ∀ x, 0 ≤ α x ∧ α x ≤ 1) (hβ : ∀ y, 0 ≤ β y ∧ β y ≤ 1) (A : Ω₀ → Ω₁ → Bool) :
    (∑ x, p₀ x * α x) * (∑ y, p₁ y * β y) ≤
      ∑ x, ∑ y, p₀ x * p₁ y * ((if A x y then α x else 0) + (if A x y then 0 else β y)) := by
  rw [Finset.sum_mul_sum]
  apply Finset.sum_le_sum; intro x _
  apply Finset.sum_le_sum; intro y _
  have hp : 0 ≤ p₀ x * p₁ y := mul_nonneg (hp₀ x) (hp₁ y)
  have key : α x * β y ≤ (if A x y then α x else 0) + (if A x y then 0 else β y) := by
    cases A x y
    · simp only [Bool.false_eq_true, if_false, zero_add]
      nlinarith [(hα x).1, (hα x).2, (hβ y).1, (hβ y).2]
    · simp only [if_true, add_zero]
      nlinarith [(hα x).1, (hα x).2, (hβ y).1, (hβ y).2]
  calc p₀ x * α x * (p₁ y * β y) = (p₀ x * p₁ y) * (α x * β y) := by ring
    _ ≤ (p₀ x * p₁ y) * ((if A x y then α x else 0) + (if A x y then 0 else β y)) :=
        mul_le_mul_of_nonneg_left key hp

end HeteroBO
