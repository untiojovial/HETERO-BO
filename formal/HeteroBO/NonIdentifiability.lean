import HeteroBO.VertexExtrema
import HeteroBO.DiagonalRestriction

/-!
# Theorem 3: the scalar curve does not identify heterogeneous safety

1. The finite probability model of Section 6 is enumerated exactly (`harmCount`): the four mask risks of
   the heterogeneous world are `1/12, 1/24, 1/8, 1/12` and those of the control world are all `1/12`.
2. The two coefficient families have equal stratum sums, hence identical diagonal (scalar) curves for
   every `r`, while `max a = 1/8 > 1/10 ≥ 1/12 = max a'`.
3. Any decision computed from the scalar curve is wrong in one of the two worlds; a randomized decision
   has worst-case error at least `1/2`.
-/

open Finset BigOperators

namespace HeteroBO

/-! ### 1. Exact enumeration of the Section 6 model -/

/-- Harm indicator: `U = u`, reference `x`, fresh `z`, keep bits `k`; `control` swaps B's coordinate.
Values range over `{0,…,5}` and `u ∈ {0,1}`. -/
def harmEvent (control k0 k1 : Bool) (u x0 x1 z0 z1 : ℕ) : Bool :=
  let y0 := if k0 then x0 else z0
  let y1 := if k1 then x1 else z1
  let xu := if u = 0 then x0 else x1
  let idx := if control then 1 - u else u
  let yb := if idx = 0 then y0 else y1
  let costA : Bool := decide (3 ≤ xu)
  let costB : Bool := decide (yb = 3 * u)
  costB && !costA

/-- Number of harmful outcomes among the `2 · 6^4 = 2592` equally likely outcomes `(u, x0, x1, z0, z1)`
(exhaustive enumeration by nested folds). -/
def harmCount (control k0 k1 : Bool) : ℕ :=
  (List.range 2).foldl (fun acc u =>
    (List.range 6).foldl (fun acc x0 =>
      (List.range 6).foldl (fun acc x1 =>
        (List.range 6).foldl (fun acc z0 =>
          (List.range 6).foldl (fun acc z1 =>
            acc + if harmEvent control k0 k1 u x0 x1 z0 z1 then 1 else 0) acc) acc) acc) acc) 0

set_option maxRecDepth 100000 in
theorem harmCount_het : harmCount false false false = 216 ∧ harmCount false false true = 108 ∧
    harmCount false true false = 324 ∧ harmCount false true true = 216 := by decide

set_option maxRecDepth 100000 in
theorem harmCount_control : harmCount true false false = 216 ∧ harmCount true false true = 216 ∧
    harmCount true true false = 216 ∧ harmCount true true true = 216 := by decide

/-! ### 2. Equal scalar curves, different heterogeneous suprema -/

/-- Mask risks of the heterogeneous world (`S` = kept slots; slot 0 = first coordinate). -/
noncomputable def aHet (S : Finset (Fin 2)) : ℝ :=
  (harmCount false (decide ((0 : Fin 2) ∈ S)) (decide ((1 : Fin 2) ∈ S)) : ℝ) / 2592

noncomputable def aCtl (S : Finset (Fin 2)) : ℝ :=
  (harmCount true (decide ((0 : Fin 2) ∈ S)) (decide ((1 : Fin 2) ∈ S)) : ℝ) / 2592

lemma aHet_values : aHet ∅ = 1/12 ∧ aHet {1} = 1/24 ∧ aHet {0} = 1/8 ∧ aHet {0, 1} = 1/12 := by
  obtain ⟨h1, h2, h3, h4⟩ := harmCount_het
  refine ⟨?_, ?_, ?_, ?_⟩ <;> simp [aHet, h1, h2, h3, h4] <;> norm_num

lemma aCtl_const (S : Finset (Fin 2)) : aCtl S = 1/12 := by
  obtain ⟨h1, h2, h3, h4⟩ := harmCount_control
  unfold aCtl
  by_cases a : (0 : Fin 2) ∈ S <;> by_cases b : (1 : Fin 2) ∈ S <;> simp [a, b, h1, h2, h3, h4] <;> norm_num

lemma univ_finset_fin2 : (Finset.univ : Finset (Finset (Fin 2))) = {∅, {0}, {1}, {0, 1}} := by decide

lemma stratumSum_het_eq_ctl (k : ℕ) : stratumSum aHet k = stratumSum aCtl k := by
  obtain ⟨h1, h2, h3, h4⟩ := aHet_values
  unfold stratumSum
  rcases Nat.lt_or_ge k 3 with hk | hk
  · interval_cases k
    · rw [Finset.powersetCard_zero]; simp [h1, aCtl_const]
    · have : (Finset.univ : Finset (Fin 2)).powersetCard 1 = {{0}, {1}} := by decide
      rw [this, Finset.sum_pair (by decide), Finset.sum_pair (by decide), h2, h3, aCtl_const, aCtl_const]
      norm_num
    · have : (Finset.univ : Finset (Fin 2)).powersetCard 2 = {{0, 1}} := by decide
      rw [this, Finset.sum_singleton, Finset.sum_singleton, h4, aCtl_const]
  · rw [Finset.powersetCard_eq_empty.mpr (by simp; omega)]
    simp

/-- The two worlds have the same scalar harm curve at every coupling level. -/
theorem same_scalar_curve (r : ℝ) : harm aHet (fun _ => r) = harm aCtl (fun _ => r) :=
  diagonal_eq_of_stratumSum_eq stratumSum_het_eq_ctl r

/-- ... and that curve is constant `1/12`. -/
theorem scalar_curve_const (r : ℝ) : harm aCtl (fun _ => r) = 1/12 := by
  unfold harm
  simp_rw [aCtl_const, ← Finset.mul_sum, sum_maskProb, mul_one]

/-- The heterogeneous world exceeds `α = 1/10` at the vertex `(1,0)`; the control never does. -/
theorem het_unsafe : harm aHet (vertex {0}) = 1/8 ∧ (1:ℝ)/8 > 1/10 := by
  refine ⟨?_, by norm_num⟩
  rw [harm_vertex]; exact aHet_values.2.2.1

theorem ctl_safe {ρ : Fin 2 → ℝ} (hρ : ρ ∈ cube 2) : harm aCtl ρ ≤ 1/10 :=
  harm_le_of_forall (fun S => by rw [aCtl_const]; norm_num) hρ

theorem scalar_safe (r : ℝ) : harm aHet (fun _ => r) ≤ 1/10 := by
  rw [same_scalar_curve, scalar_curve_const]; norm_num

/-! ### 3. Impossibility for decisions based on the scalar curve -/

/-- No decision rule that only sees the scalar curve is correct in both worlds. -/
theorem no_curve_based_decision (φ : (ℝ → ℝ) → Prop) :
    ¬ ((φ (fun r => harm aHet (fun _ => r)) ↔ ∀ ρ ∈ cube 2, harm aHet ρ ≤ 1/10) ∧
       (φ (fun r => harm aCtl (fun _ => r)) ↔ ∀ ρ ∈ cube 2, harm aCtl ρ ≤ 1/10)) := by
  rintro ⟨h1, h2⟩
  have hcurve : (fun r => harm aHet (fun _ => r)) = (fun r => harm aCtl (fun _ => r)) :=
    funext same_scalar_curve
  have hsafe : φ (fun r => harm aCtl (fun _ => r)) := h2.mpr (fun ρ hρ => ctl_safe hρ)
  rw [← hcurve] at hsafe
  have := h1.mp hsafe (vertex {0}) (vertex_mem_cube _)
  rw [het_unsafe.1] at this
  norm_num at this

/-- Randomized rule accepting with probability `p` (a function of the common curve): worst-case error
`max(p, 1 - p) ≥ 1/2`, with equality at `p = 1/2`. -/
theorem minimax_error (p : ℝ) : (1:ℝ)/2 ≤ max p (1 - p) := by
  rcases le_total p (1/2) with h | h
  · exact le_max_of_le_right (by linarith)
  · exact le_max_of_le_left h

end HeteroBO
