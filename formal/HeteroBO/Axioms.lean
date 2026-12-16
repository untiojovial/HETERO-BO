import HeteroBO.VertexExtrema
import HeteroBO.DiagonalRestriction
import HeteroBO.NonIdentifiability
import HeteroBO.PartialIdentification
import HeteroBO.CrossingBound
import HeteroBO.LocalMinimax
import HeteroBO.ImportanceIdentity
import HeteroBO.OverlapMoments
import HeteroBO.Truncation
import HeteroBO.BranchBound
import HeteroBO.Identification
import HeteroBO.OverlapTheorem
import HeteroBO.LowerBound

/-! Axiom audit: every main theorem must depend only on `propext`, `Classical.choice`, `Quot.sound`. -/

#print axioms HeteroBO.sum_maskProb
#print axioms HeteroBO.isGreatest_harm
#print axioms HeteroBO.isLeast_harm
#print axioms HeteroBO.harm_diagonal_bernstein
#print axioms HeteroBO.diagonal_eq_of_stratumSum_eq
#print axioms HeteroBO.harmCount_het
#print axioms HeteroBO.harmCount_control
#print axioms HeteroBO.same_scalar_curve
#print axioms HeteroBO.no_curve_based_decision
#print axioms HeteroBO.minimax_error
#print axioms HeteroBO.stratumMean_le
#print axioms HeteroBO.coeff_le_min
#print axioms HeteroBO.crossing_sq
#print axioms HeteroBO.crossing_sqrt
#print axioms HeteroBO.harm_zero_of_indep_zero
#print axioms HeteroBO.mixture_bound
#print axioms HeteroBO.minimax_lower
#print axioms HeteroBO.minimax_attained
#print axioms HeteroBO.lambda_star
#print axioms HeteroBO.local_second_moment
#print axioms HeteroBO.kappa_half_uniform
#print axioms HeteroBO.change_of_measure
#print axioms HeteroBO.importance_identity
#print axioms HeteroBO.second_moment_le
#print axioms HeteroBO.uniform_local_moments
#print axioms HeteroBO.truncation_sandwich
#print axioms HeteroBO.objective_le_partialBound
#print axioms HeteroBO.completion_le
#print axioms HeteroBO.swap_identity
#print axioms HeteroBO.reverse_crossing
#print axioms HeteroBO.asymmetry_core
#print axioms HeteroBO.lazy_sampling
#print axioms HeteroBO.actM_fresh
#print axioms HeteroBO.overlap_change_of_measure
#print axioms HeteroBO.run_invA
#print axioms HeteroBO.emit_is_reference
#print axioms HeteroBO.kernel_eq_off_shared
#print axioms HeteroBO.kernel_shared
#print axioms HeteroBO.weighted_step
#print axioms HeteroBO.weighted_step_eq
#print axioms HeteroBO.prod_mix_eq_sum
#print axioms HeteroBO.mix_moment_ge
