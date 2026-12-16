from fractions import Fraction as F

from hypothesis import given, settings, strategies as st

from heterobo.importance import coin_weight_second_moment, local_weights, overlap_exceedance, proposal_moments
from heterobo.masks import all_masks
from heterobo.trajectories import random_world
from heterobo.worlds import mask_risks, uniform_pmf


def test_uniform_weights_section_8_3():
    R = 5
    w0, w1 = local_weights(uniform_pmf(R), 2, 2, F(1, 2))
    assert (w0, w1) == (F(2, R + 1), F(2 * R, R + 1))
    assert local_weights(uniform_pmf(R), 2, 3, F(1, 2)) == (F(2), F(0))


@given(st.integers(0, 10**6), st.sampled_from(["mixed", "full", "none"]), st.booleans(),
       st.sampled_from([F(1, 4), F(1, 2), F(2, 3)]))
@settings(max_examples=40, deadline=None)
def test_change_of_measure_and_truncation(seed, overlap, uniform, lam):
    w = random_world(seed, N=4, R=2, depth_a=2, depth_b=3, n_u=2, uniform=uniform, overlap=overlap)
    a = mask_risks(w)
    for d in range(w.q + 1):
        mom = proposal_moments(w, lam, depth=d)
        for m in all_masks(w.q):
            mm = mom[m]
            assert mm.a_is == a[m] and mm.mean_w == 1 and mm.martingale == 1
            assert mm.lower <= a[m] <= mm.upper
            assert mm.upper - mm.lower == overlap_exceedance(w, m, d)


@given(st.integers(0, 10**6))
@settings(max_examples=20, deadline=None)
def test_second_moment_bound_and_rao_blackwell(seed):
    w = random_world(seed, N=3, R=3, depth_a=2, depth_b=3, overlap="full")
    mom = proposal_moments(w, F(1, 2))
    v = F(3, 2)
    for m, mm in mom.items():
        assert mm.second_w <= v ** mm.max_overlap
        assert mm.max_w <= 2 ** mm.max_overlap
        assert mm.second_w <= coin_weight_second_moment(w, m)


@given(st.integers(0, 10**6))
@settings(max_examples=20, deadline=None)
def test_truncated_estimator_second_moment(seed):
    """E_Q[(W^(d) (D 1{M<=d} + 1{M>d}))^2] <= v^d for every depth d (stopped martingale)."""
    w = random_world(seed, N=3, R=3, depth_a=2, depth_b=3, overlap="full")
    v = F(3, 2)
    for d in range(w.q + 1):
        for m, mm in proposal_moments(w, F(1, 2), depth=d).items():
            assert mm.second_trunc <= v**d
