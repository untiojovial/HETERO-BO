import HeteroBO.Basic

/-!
# Section 9: the minimax proposal for one shared revelation

Reference value `x` with mass `π = P(x) ∈ [0,1)`.  For any proposal `Q` with `Q(x) = p ∈ (0,1)`:
`V₁ = 1/p` and `V₀ ≥ π²/p + (1-π)²/(1-p)` (Sedrakyan/Cauchy–Schwarz off `x`, `refresh_lower`).
We prove `max(V₀, V₁) ≥ 2/(1+π)` for every proposal, with equality for `Q = (δₓ + P)/2`
(`p = (1+π)/2`), where `V₀ = V₁ = 2/(1+π)`.  For uniform `P` on `R` values, `π = 1/R` and the minimax
value is `v_R = 2R/(R+1)`.
-/

open Finset BigOperators

namespace HeteroBO

/-- Cauchy–Schwarz off the reference value: `∑ P(y)²/Q(y) ≥ (∑ P)²/(∑ Q)`. -/
theorem refresh_lower {ι : Type*} (s : Finset ι) (P Q : ι → ℝ) (hQ : ∀ y ∈ s, 0 < Q y) :
    (∑ y ∈ s, P y) ^ 2 / ∑ y ∈ s, Q y ≤ ∑ y ∈ s, P y ^ 2 / Q y :=
  Finset.sq_sum_div_le_sum_sq_div s P hQ

/-- Reduced refresh second moment `π²/p + (1-π)²/(1-p)`. -/
noncomputable def V0 (π p : ℝ) : ℝ := π ^ 2 / p + (1 - π) ^ 2 / (1 - p)

noncomputable def V1 (p : ℝ) : ℝ := 1 / p

theorem minimax_lower (π p : ℝ) (hπ0 : 0 ≤ π) (hπ1 : π < 1) (hp0 : 0 < p) (hp1 : p < 1) :
    2 / (1 + π) ≤ max (V0 π p) (V1 p) := by
  rcases le_or_lt p ((1 + π) / 2) with h | h
  · apply le_max_of_le_right
    unfold V1
    rw [div_le_div_iff₀ (by linarith) hp0]
    linarith
  · apply le_max_of_le_left
    unfold V0
    have h1p : 0 < 1 - p := by linarith
    have h1π : 0 < 1 + π := by linarith
    rw [div_add_div _ _ hp0.ne' h1p.ne', div_le_div_iff₀ h1π (mul_pos hp0 h1p)]
    -- 2 p (1-p) ≤ (1+π)(π²(1-p) + (1-π)² p)  ⇔  0 ≤ 2 (p - (1+π)/2)(p - π²)
    have hπ2 : π ^ 2 ≤ π := by nlinarith
    nlinarith [mul_nonneg (le_of_lt (sub_pos.mpr h)) (by nlinarith : (0:ℝ) ≤ p - π ^ 2)]

theorem minimax_attained (π : ℝ) (hπ0 : 0 ≤ π) (hπ1 : π < 1) :
    V0 π ((1 + π) / 2) = 2 / (1 + π) ∧ V1 ((1 + π) / 2) = 2 / (1 + π) := by
  have h1 : (0:ℝ) < 1 + π := by linarith
  have h2 : (0:ℝ) < 1 - π := by linarith
  constructor
  · unfold V0
    have : 1 - (1 + π) / 2 = (1 - π) / 2 := by ring
    rw [this]
    field_simp
    ring
  · unfold V1; field_simp

/-- The mixture `Q_λ = λ δₓ + (1-λ) P` has `Q(x) = λ + (1-λ)π`; it equals the minimax point iff `λ = 1/2`. -/
theorem lambda_star (π lam : ℝ) (hπ1 : π < 1) :
    lam + (1 - lam) * π = (1 + π) / 2 ↔ lam = 1 / 2 := by
  constructor
  · intro h
    have : (lam - 1/2) * (1 - π) = 0 := by linarith
    rcases mul_eq_zero.mp this with h' | h'
    · linarith
    · exact absurd h' (by linarith)
  · intro h; subst h; ring

/-- Uniform marginals on `R ≥ 1` values: `v_R = 2R/(R+1)`. -/
theorem v_uniform (R : ℝ) (hR : 1 ≤ R) : 2 / (1 + 1 / R) = 2 * R / (R + 1) := by
  have : (0:ℝ) < R := by linarith
  field_simp

/-- **Local (box) certification, Section 7.7.** For the proposal `Q_r = r δₓ + (1-r) P` and the target
`T_ρ = ρ δₓ + (1-ρ) P` (aggregated over `y ≠ x`, where both are proportional to `P`), the conditional second
moment of the likelihood ratio is `1 + (ρ - r)² κ` with `κ = (1-π)²/(r+(1-r)π) + (1-π)/(1-r)`. -/
theorem local_second_moment (π r ρ : ℝ) (hπ0 : 0 ≤ π) (hr0 : 0 < r) (hr1 : r < 1) :
    (ρ + (1 - ρ) * π) ^ 2 / (r + (1 - r) * π) + (1 - ρ) ^ 2 * (1 - π) / (1 - r) =
      1 + (ρ - r) ^ 2 * ((1 - π) ^ 2 / (r + (1 - r) * π) + (1 - π) / (1 - r)) := by
  have h1 : 0 < r + (1 - r) * π := by nlinarith
  have h2 : (0:ℝ) < 1 - r := by linarith
  field_simp
  ring

/-- At the centre `r = 1/2` with uniform marginals (`π = 1/R`): `κ = 4(R-1)/(R+1) ≤ 4`. -/
theorem kappa_half_uniform (R : ℝ) (hR : 1 ≤ R) :
    (1 - 1/R) ^ 2 / (1/2 + (1 - 1/2) * (1/R)) + (1 - 1/R) / (1 - 1/2) = 4 * (R - 1) / (R + 1) := by
  have : (0:ℝ) < R := by linarith
  field_simp
  ring

end HeteroBO
