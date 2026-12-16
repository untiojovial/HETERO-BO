import HeteroBO.Basic

/-!
# Theorem 5: adaptive change of measure (finite histories, optional stopping)

Histories are lists of revealed values in a finite type `V`.  `P h` and `Q h` are the conditional laws
of the next revealed value given the history `h` under the target mask and under the proposal.  They may
depend on `h` arbitrarily: this covers adaptive queries, the predictable shared/non-shared status of
the next query, and the reference values read by `A` (which are part of the conditioning information).
`stop h` ends the process before the next revelation (used for the truncation of Theorem 6).

`EP T h f` is the target expectation of `f` (evaluated at the final or stopped history) and
`EQW T h acc f` the proposal expectation of `acc · W · f`, where `W` multiplies the likelihood ratios
`P h v / Q h v` along the path.  If `Q h v = 0 → P h v = 0` then `EQW T h acc f = acc · EP T h f`.
-/

open Finset BigOperators

namespace HeteroBO

variable {V : Type*} [Fintype V]

section
variable (P Q : List V → V → ℝ) (stop : List V → Prop) [DecidablePred stop]

noncomputable def EP : ℕ → List V → (List V → ℝ) → ℝ
  | 0, h, f => f h
  | T + 1, h, f => if stop h then f h else ∑ v, P h v * EP T (h ++ [v]) f

noncomputable def EQW : ℕ → List V → ℝ → (List V → ℝ) → ℝ
  | 0, h, acc, f => acc * f h
  | T + 1, h, acc, f =>
      if stop h then acc * f h else ∑ v, Q h v * EQW T (h ++ [v]) (acc * (P h v / Q h v)) f
end

theorem change_of_measure (P Q : List V → V → ℝ) (stop : List V → Prop) [DecidablePred stop]
    (hac : ∀ h v, Q h v = 0 → P h v = 0) (T : ℕ) :
    ∀ (h : List V) (acc : ℝ) (f : List V → ℝ), EQW P Q stop T h acc f = acc * EP P stop T h f := by
  induction T with
  | zero => intro h acc f; rfl
  | succ T ih =>
    intro h acc f
    simp only [EQW, EP]
    split_ifs with hs
    · rfl
    · rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro v _
      rw [ih]
      by_cases hq : Q h v = 0
      · rw [hq, hac h v hq]; ring
      · field_simp
        ring

/-- Specialization: with `acc = 1` the proposal expectation of `W · f` equals the target expectation. -/
theorem importance_identity (P Q : List V → V → ℝ) (stop : List V → Prop) [DecidablePred stop]
    (hac : ∀ h v, Q h v = 0 → P h v = 0) (T : ℕ) (f : List V → ℝ) :
    EQW P Q stop T [] 1 f = EP P stop T [] f := by
  rw [change_of_measure P Q stop hac, one_mul]

/-- One shared revelation with uniform marginals on `R` values and proposal `(δₓ + P)/2`: the local
weights of Section 8.3 integrate any function correctly (keep target). -/
theorem uniform_keep_weight (R : ℕ) (hR : 1 ≤ R) (x : Fin R) (g : Fin R → ℝ) :
    ∑ y : Fin R, ((if y = x then 1/2 else 0) + 1/2 * (1 / R)) *
      ((if y = x then 1 else 0) / (1/2 + 1/2 * (1 / (R:ℝ)))) * g y = g x := by
  have hR' : (0:ℝ) < R := by exact_mod_cast hR
  have hden : (1/2 + 1/2 * (1 / (R:ℝ))) ≠ 0 := by positivity
  rw [Finset.sum_eq_single x]
  · simp; field_simp
  · intro y _ hy; simp [hy]
  · simp

end HeteroBO
