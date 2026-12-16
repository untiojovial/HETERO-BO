import HeteroBO.Definitions

/-!
# Theorem 2: extrema of the heterogeneous harm are attained at vertices

`H` is a convex combination of the coefficients `a_S` on the cube, and `H(vertex S) = a_S`.
Hence `max_{ρ ∈ [0,1]^q} H(ρ) = max_S a_S` and likewise for the minimum.
-/

open Finset BigOperators

namespace HeteroBO

variable {q : ℕ}

/-- At the vertex of `S` the only mask with positive probability is `S` itself. -/
lemma maskProb_vertex (S T : Finset (Fin q)) : maskProb (vertex S) T = if T = S then 1 else 0 := by
  unfold maskProb vertex
  have : ∀ t : Fin q, (if t ∈ T then (if t ∈ S then (1:ℝ) else 0) else 1 - (if t ∈ S then 1 else 0)) =
      (if (t ∈ T ↔ t ∈ S) then 1 else 0) := by
    intro t
    by_cases h1 : t ∈ T <;> by_cases h2 : t ∈ S <;> simp [h1, h2]
  simp_rw [this]
  rw [Fintype.prod_boole]
  congr 1
  apply propext
  constructor
  · intro h; ext t; exact h t
  · intro h t; rw [h]

lemma harm_vertex (a : Finset (Fin q) → ℝ) (S : Finset (Fin q)) : harm a (vertex S) = a S := by
  unfold harm
  simp_rw [maskProb_vertex]
  simp

lemma vertex_mem_cube (S : Finset (Fin q)) : vertex S ∈ cube q := by
  intro t
  unfold vertex
  split_ifs <;> norm_num

/-- Upper bound: on the cube, `H ≤ c` whenever every coefficient is `≤ c`. -/
lemma harm_le_of_forall {a : Finset (Fin q) → ℝ} {c : ℝ} (ha : ∀ S, a S ≤ c) {ρ : Fin q → ℝ}
    (hρ : ρ ∈ cube q) : harm a ρ ≤ c := by
  unfold harm
  calc ∑ S, a S * maskProb ρ S ≤ ∑ S, c * maskProb ρ S := by
        apply Finset.sum_le_sum
        intro S _
        exact mul_le_mul_of_nonneg_right (ha S) (maskProb_nonneg hρ S)
    _ = c := by rw [← Finset.mul_sum, sum_maskProb, mul_one]

lemma le_harm_of_forall {a : Finset (Fin q) → ℝ} {c : ℝ} (ha : ∀ S, c ≤ a S) {ρ : Fin q → ℝ}
    (hρ : ρ ∈ cube q) : c ≤ harm a ρ := by
  unfold harm
  calc c = ∑ S, c * maskProb ρ S := by rw [← Finset.mul_sum, sum_maskProb, mul_one]
    _ ≤ ∑ S, a S * maskProb ρ S := by
        apply Finset.sum_le_sum
        intro S _
        exact mul_le_mul_of_nonneg_right (ha S) (maskProb_nonneg hρ S)

/-- **Theorem 2 (maximum).** The supremum of `H` over `[0,1]^q` is `max_S a_S`, attained at a vertex. -/
theorem isGreatest_harm (a : Finset (Fin q) → ℝ) :
    IsGreatest (harm a '' cube q) (Finset.univ.sup' Finset.univ_nonempty a) := by
  constructor
  · obtain ⟨S, -, hS⟩ := Finset.exists_mem_eq_sup' Finset.univ_nonempty a
    exact ⟨vertex S, vertex_mem_cube S, by rw [harm_vertex, hS]⟩
  · rintro _ ⟨ρ, hρ, rfl⟩
    exact harm_le_of_forall (fun S => Finset.le_sup' a (Finset.mem_univ S)) hρ

/-- **Theorem 2 (minimum).** -/
theorem isLeast_harm (a : Finset (Fin q) → ℝ) :
    IsLeast (harm a '' cube q) (Finset.univ.inf' Finset.univ_nonempty a) := by
  constructor
  · obtain ⟨S, -, hS⟩ := Finset.exists_mem_eq_inf' Finset.univ_nonempty a
    exact ⟨vertex S, vertex_mem_cube S, by rw [harm_vertex, hS]⟩
  · rintro _ ⟨ρ, hρ, rfl⟩
    exact le_harm_of_forall (fun S => Finset.inf'_le a (Finset.mem_univ S)) hρ

end HeteroBO
