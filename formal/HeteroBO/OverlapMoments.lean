import HeteroBO.ImportanceIdentity

/-!
# Section 9.1: the second moment of the overlap weight is at most `v^d`

`EQ2 T h` is the proposal expectation of the squared likelihood ratio from `h` on.  If at every history
the local second moment `∑_v Q (P/Q)²` is at most `v` when the next revelation is shared and at most `1`
otherwise (it equals `1` there because `P = Q`), and no path from `h` contains more than `k` shared
revelations, then `EQ2 T h ≤ v^k` (`v ≥ 1`).  The proof is the predictable-normalization (martingale)
argument; it does NOT use the false substitution `E[W²] ≤ E_Q[v^M]`.
-/

open Finset BigOperators

namespace HeteroBO

variable {V : Type*} [Fintype V]

section
variable (P Q : List V → V → ℝ) (stop : List V → Prop) [DecidablePred stop]

noncomputable def EQ2 : ℕ → List V → ℝ
  | 0, _ => 1
  | T + 1, h => if stop h then 1 else ∑ v, Q h v * (P h v / Q h v) ^ 2 * EQ2 T (h ++ [v])

variable (shared : List V → Prop) [DecidablePred shared]

/-- Every path of length `≤ T` from `h` meets at most `k` shared revelations. -/
def OverlapBudget : ℕ → List V → ℕ → Prop
  | 0, _, _ => True
  | T + 1, h, k =>
      stop h ∨ (shared h ∧ 1 ≤ k ∧ ∀ v, OverlapBudget T (h ++ [v]) (k - 1)) ∨
        (¬ shared h ∧ ∀ v, OverlapBudget T (h ++ [v]) k)
end

theorem second_moment_le (P Q : List V → V → ℝ) (stop : List V → Prop) [DecidablePred stop]
    (shared : List V → Prop) [DecidablePred shared] (v : ℝ) (hv : 1 ≤ v)
    (hQ : ∀ h y, 0 ≤ Q h y)
    (hloc : ∀ h, ∑ y, Q h y * (P h y / Q h y) ^ 2 ≤ if shared h then v else 1) (T : ℕ) :
    ∀ h k, OverlapBudget stop shared T h k → EQ2 P Q stop T h ≤ v ^ k := by
  induction T with
  | zero => intro h k _; simp [EQ2]; exact one_le_pow₀ hv
  | succ T ih =>
    intro h k hb
    simp only [EQ2]
    split_ifs with hs
    · exact one_le_pow₀ hv
    · simp only [OverlapBudget] at hb
      have hcoef : ∀ y, 0 ≤ Q h y * (P h y / Q h y) ^ 2 := fun y => mul_nonneg (hQ h y) (sq_nonneg _)
      rcases hb with hb | ⟨hsh, hk, hnext⟩ | ⟨hns, hnext⟩
      · exact absurd hb hs
      · calc ∑ y, Q h y * (P h y / Q h y) ^ 2 * EQ2 P Q stop T (h ++ [y])
            ≤ ∑ y, Q h y * (P h y / Q h y) ^ 2 * v ^ (k - 1) :=
              Finset.sum_le_sum fun y _ => mul_le_mul_of_nonneg_left (ih _ _ (hnext y)) (hcoef y)
          _ = (∑ y, Q h y * (P h y / Q h y) ^ 2) * v ^ (k - 1) := by rw [Finset.sum_mul]
          _ ≤ v * v ^ (k - 1) := by
              apply mul_le_mul_of_nonneg_right _ (pow_nonneg (by linarith) _)
              have := hloc h; rw [if_pos hsh] at this; exact this
          _ = v ^ k := by rw [← pow_succ']; congr 1; omega
      · calc ∑ y, Q h y * (P h y / Q h y) ^ 2 * EQ2 P Q stop T (h ++ [y])
            ≤ ∑ y, Q h y * (P h y / Q h y) ^ 2 * v ^ k :=
              Finset.sum_le_sum fun y _ => mul_le_mul_of_nonneg_left (ih _ _ (hnext y)) (hcoef y)
          _ = (∑ y, Q h y * (P h y / Q h y) ^ 2) * v ^ k := by rw [Finset.sum_mul]
          _ ≤ 1 * v ^ k := by
              apply mul_le_mul_of_nonneg_right _ (pow_nonneg (by linarith) _)
              have := hloc h; rw [if_neg hns] at this; exact this
          _ = v ^ k := one_mul _

/-- Local second moments for uniform marginals on `R ≥ 1` values and proposal `(δₓ + P)/2`:
keep weight `V₁ = 2R/(R+1)`, refresh weight `V₀ = 2R/(R+1)` (they coincide: `λ = 1/2` is minimax). -/
theorem uniform_local_moments (R : ℝ) (hR : 1 ≤ R) :
    let p := (1:ℝ)/2 + 1/2 * (1/R)            -- Q(x)
    (p * (1/p) ^ 2 = 2 * R / (R + 1)) ∧
    (p * ((1/R) / p) ^ 2 + (R - 1) * ((1/2) * (1/R)) * ((1/R) / ((1/2) * (1/R))) ^ 2 = 2 * R / (R + 1)) := by
  intro p
  have hR0 : (0:ℝ) < R := by linarith
  constructor
  · simp only [p]; field_simp; ring
  · simp only [p]; field_simp; ring

end HeteroBO
