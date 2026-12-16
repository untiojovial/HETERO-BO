import HeteroBO.LocalMinimax

/-!
# Phase 4: the `v^d` factor is unavoidable for per-revelation importance sampling

* `weighted_step`: for every proposal with `Q(x) = p ∈ (0,1)` (reduced refresh moment, which is a lower bound
  for any proposal by `refresh_lower`), `μ₀ V₀ + μ₁ V₁ ≥ 2/(1+π)` with `μ₀ = 1/(2(1+π))`, `μ₁ = 1 - μ₀`.
  Key identity: `(1+π)²(1-p) + (1-π)²p - 4p(1-p) = (1+π-2p)²`.
* `prod_mix_eq_sum`: along a path, `∑_m μ(m) ∏_t g_t(m_t) = ∏_t (μ₀ g_t(0) + μ₁ g_t(1))` for the product law `μ`.
* `mix_moment_ge`: if every step's conditional expectation of the local mixed factor is `≥ v`, the
  expectation after `T` steps is `≥ v^T` (adaptive proposals allowed: the factor may depend on the past).
Together (docs/COMPLEXITY_PHASE4.md, Theorem L1): `max_m E_Q[W_m²] ≥ Σ_m μ(m) E_Q[W_m²] ≥ (2/(1+π))^d`.
-/

open Finset BigOperators

namespace HeteroBO

theorem weighted_step (π p : ℝ) (hπ0 : 0 ≤ π) (hπ1 : π < 1) (hp0 : 0 < p) (hp1 : p < 1) :
    2 / (1 + π) ≤ (1 / (2 * (1 + π))) * V0 π p + (1 - 1 / (2 * (1 + π))) * V1 p := by
  unfold V0 V1
  have h1 : (0:ℝ) < 1 + π := by linarith
  have h2 : (0:ℝ) < 1 - p := by linarith
  rw [div_le_iff₀ h1]
  have key : (1 / (2 * (1 + π)) * (π ^ 2 / p + (1 - π) ^ 2 / (1 - p)) + (1 - 1 / (2 * (1 + π))) * (1 / p)) * (1 + π)
      = ((1 + π) ^ 2 / p + (1 - π) ^ 2 / (1 - p)) / 2 := by
    field_simp; ring
  rw [key]
  rw [le_div_iff₀ (by norm_num : (0:ℝ) < 2)]
  rw [div_add_div _ _ hp0.ne' h2.ne', le_div_iff₀ (mul_pos hp0 h2)]
  nlinarith [sq_nonneg (1 + π - 2 * p)]

/-- Equality at the half mixture `p = (1+π)/2`. -/
theorem weighted_step_eq (π : ℝ) (hπ0 : 0 ≤ π) (hπ1 : π < 1) :
    (1 / (2 * (1 + π))) * V0 π ((1 + π) / 2) + (1 - 1 / (2 * (1 + π))) * V1 ((1 + π) / 2) = 2 / (1 + π) := by
  obtain ⟨h0, h1⟩ := minimax_attained π hπ0 hπ1
  rw [h0, h1]; ring

/-- Sum over masks of a product of per-slot factors, under the product law with weights `μ₀, μ₁`. -/
theorem prod_mix_eq_sum {d : ℕ} (g : Fin d → Bool → ℝ) (μ : Bool → ℝ) :
    ∏ t, (μ false * g t false + μ true * g t true) = ∑ m : Fin d → Bool, ∏ t, μ (m t) * g t (m t) := by
  have : ∀ t, μ false * g t false + μ true * g t true = ∑ b, μ b * g t b := by
    intro t; rw [Fintype.sum_bool]; ring
  simp only [this]
  exact Fintype.prod_sum (fun t b => μ b * g t b)

section
variable {V : Type*} [Fintype V]

/-- Expectation, under kernels `Q`, of the product of local factors `G` over `T` steps (no stopping). -/
noncomputable def mixMoment (Q G : List V → V → ℝ) : ℕ → List V → ℝ
  | 0, _ => 1
  | T + 1, h => ∑ y, Q h y * G h y * mixMoment Q G T (h ++ [y])

theorem mix_moment_ge (Q G : List V → V → ℝ) (v : ℝ) (hv : 0 ≤ v)
    (hQ : ∀ h y, 0 ≤ Q h y) (hG : ∀ h y, 0 ≤ G h y) (hstep : ∀ h, v ≤ ∑ y, Q h y * G h y) (T : ℕ) :
    ∀ h, v ^ T ≤ mixMoment Q G T h := by
  induction T with
  | zero => intro h; simp [mixMoment]
  | succ T ih =>
    intro h
    simp only [mixMoment]
    calc v ^ (T + 1) = v * v ^ T := by ring
      _ ≤ (∑ y, Q h y * G h y) * v ^ T := mul_le_mul_of_nonneg_right (hstep h) (pow_nonneg hv _)
      _ = ∑ y, Q h y * G h y * v ^ T := by rw [Finset.sum_mul]
      _ ≤ ∑ y, Q h y * G h y * mixMoment Q G T (h ++ [y]) :=
          Finset.sum_le_sum fun y _ => mul_le_mul_of_nonneg_left (ih _) (mul_nonneg (hQ h y) (hG h y))
end

end HeteroBO
