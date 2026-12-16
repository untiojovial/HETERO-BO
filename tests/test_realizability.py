"""Phase 2 (identification) — exact tests."""
from fractions import Fraction as F

from hypothesis import given, settings, strategies as st

from heterobo.identifiability import control_world, heterogeneous_world
from heterobo.masks import all_masks
from heterobo.realizability import (conditional_marginals, identification_summary, makarov_extremal_world,
                                    makarov_lower, makarov_lower_lp, makarov_upper, mask_risk_given_u,
                                    reverse_crossing_lower, spectral_beta, swap_bounds, swap_joint)
from heterobo.trajectories import random_world
from heterobo.worlds import mask_risks

law = st.lists(st.tuples(st.integers(0, 7), st.integers(1, 5)), min_size=1, max_size=4, unique_by=lambda t: t[0])


def _pmf(pairs):
    s = sum(w for _, w in pairs)
    return {F(v): F(w, s) for v, w in pairs}


@given(law, law, st.integers(0, 2))
@settings(max_examples=150, deadline=None)
def test_makarov_lower_matches_lp(la, lb, d):
    fa, fb = _pmf(la), _pmf(lb)
    assert abs(float(makarov_lower(fa, fb, F(d))) - makarov_lower_lp(fa, fb, F(d))) < 1e-9


@given(law, law, st.integers(0, 2), st.booleans())
@settings(max_examples=100, deadline=None)
def test_makarov_attained_by_realizable_world(la, lb, d, mx):
    """Sharpness: a q = 1 world with the given marginals attains the Makarov sup (inf) at the all-keep mask."""
    fa, fb = _pmf(la), _pmf(lb)
    w = makarov_extremal_world(fa, fb, F(d), mx)
    fa2, fb2, _ = conditional_marginals(w, 0)
    assert fa2 == fa and fb2 == fb
    assert mask_risks(w)[(1,)] == (makarov_upper(fa, fb, F(d)) if mx else makarov_lower(fa, fb, F(d)))


@given(st.integers(0, 10**6), st.booleans())
@settings(max_examples=25, deadline=None)
def test_swap_identity_and_single_mask_bounds(seed, uniform):
    w = random_world(seed, N=3, R=2, depth_a=2, depth_b=3, n_u=2, uniform=uniform, overlap="mixed")
    for u in w.u_pmf:
        fa, fb, p0 = conditional_marginals(w, u)
        plo, phi = swap_bounds(fa, fb, w.delta)
        beta = spectral_beta(fa, fb, w.delta)
        for m in all_masks(w.q):
            mb = tuple(1 - x for x in m)
            am, amb = mask_risk_given_u(w, m, u), mask_risk_given_u(w, mb, u)
            s = F(0)
            for p, c1, c2, cb in swap_joint(w, m, u):
                s += p * ((cb > min(c1, c2) + w.delta) + (cb > max(c1, c2) + w.delta))
            assert s == am + amb and plo <= s <= phi                            # swap identity + bounds
            assert makarov_lower(fa, fb, w.delta) <= am <= makarov_upper(fa, fb, w.delta)
            assert am >= reverse_crossing_lower(fa, fb, p0)                    # reverse crossing
            assert abs(float(am - p0)) <= beta + 1e-12                         # covariance bound


def test_scalar_information_bounds_identical_in_section6_pair():
    """Theorem 3 consequence: every bound built from scalar information is the same in both worlds (>= 1/8)."""
    sh = identification_summary(heterogeneous_world(), mask_risks(heterogeneous_world()))
    sc = identification_summary(control_world(), mask_risks(control_world()))
    for k in ("prop4", "crossing", "makarov", "swap_single", "lp"):
        assert abs(sh[k] - sc[k]) < 1e-12 and sh[k] >= 1 / 8


@given(st.integers(0, 10**6), st.booleans())
@settings(max_examples=60, deadline=None)
def test_asymmetry_bound_q2_binary(seed, uniform):
    from heterobo.realizability import asymmetry_bound
    w = random_world(seed, N=3, R=2 + seed % 2, depth_a=2, depth_b=2, n_u=2, uniform=uniform, overlap="full",
                     costs=(0, 1))
    if w.q != 2:
        return
    for u in w.u_pmf:
        _, fb, _ = conditional_marginals(w, u)
        r = fb.get(F(1), F(0))
        assert abs(mask_risk_given_u(w, (1, 0), u) - mask_risk_given_u(w, (0, 1), u)) <= asymmetry_bound(r)
