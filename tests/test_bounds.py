import itertools
import random
from fractions import Fraction as F

import numpy as np
from hypothesis import given, settings, strategies as st

from heterobo.branch_bound import brute_force, evaluate, maximize
from heterobo.concentration import bernstein_radius, maurer_upper_radius, sample_size_maurer
from heterobo.hardness import cut_value, maxcut_estimator_instance, maxcut_world
from heterobo.moments import minimax_point, v0_mixture, v0_reduced, v1_mixture
from heterobo.partial_bounds import (crossing_bound, independent_harm, makarov_upper, makarov_upper_lp,
                                     stratum_bounds, stratum_extremal_coefficients)
from heterobo.worlds import mask_risks

law = st.lists(st.tuples(st.integers(0, 9), st.integers(1, 9)), min_size=1, max_size=5, unique_by=lambda t: t[0])


def _pmf(pairs):
    s = sum(w for _, w in pairs)
    return {F(v): F(w, s) for v, w in pairs}


@given(law, law, st.integers(0, 3))
@settings(max_examples=200, deadline=None)
def test_makarov_sharp_and_dominated_by_crossing(la, lb, d):
    fa, fb, delta = _pmf(la), _pmf(lb), F(d)
    mk = makarov_upper(fa, fb, delta)
    assert abs(float(mk) - makarov_upper_lp(fa, fb, delta)) < 1e-9
    assert float(mk) <= crossing_bound(independent_harm(fa, fb, delta)) + 1e-12


def test_stratum_bounds_sharp():
    b = [F(1, 10), F(1, 9), F(1, 30), F(1, 2)]
    lo, hi = stratum_bounds(b)
    ext = stratum_extremal_coefficients(b)
    assert lo == F(1, 2) and hi == max(max(v) for v in ext)
    assert all(sum(v) / len(v) == bk for v, bk in zip(ext, b))


@given(st.fractions(0, 1, max_denominator=40))
def test_minimax_proposal(pi):
    p, lam, V = minimax_point(pi)
    assert v0_mixture(lam, pi) == v1_mixture(lam, pi) == V == 2 / (1 + pi)
    for k in range(1, 40):
        pp = F(k, 40)
        assert max(v0_reduced(pp, pi), 1 / pp) >= V


def test_branch_and_bound_matches_brute_force():
    rng = np.random.default_rng(3)
    for _ in range(100):
        n, q = rng.integers(1, 30), rng.integers(1, 10)
        W0 = rng.choice([2 / 3, 2.0, 1.0], size=(n, q))
        W1 = rng.choice([4 / 3, 0.0, 1.0], size=(n, q))
        c = rng.random(n)
        r = maximize(c, W0, W1)
        bf, _ = brute_force(c, W0, W1)
        assert r.complete and abs(r.lower - bf) < 1e-12 and r.upper >= bf


def test_maxcut_reductions():
    rnd = random.Random(1)
    for _ in range(4):
        n = rnd.randint(3, 5)
        edges = [e for e in itertools.combinations(range(n), 2) if rnd.random() < 0.6] or [(0, 1)]
        world, const, kappa = maxcut_world(n, edges)
        a = mask_risks(world)
        assert all(a[m] == const + kappa * cut_value(edges, m) for m in a)
        c, W0, W1, cst, kp = maxcut_estimator_instance(n, edges)
        for m in itertools.product((0, 1), repeat=n):
            assert abs(evaluate(c, W0, W1, m) - (cst + kp * cut_value(edges, m))) < 1e-12


def test_concentration_radii():
    import math
    # Bernstein radius solves n eps^2 >= L (2 s2 + 2 b eps / 3)
    n, s2, b, q, g = 5000, 2.0, 8.0, 11, 0.05
    eps = bernstein_radius(n, s2, b, q, g)
    L = q * math.log(2) + math.log(2 / g)
    assert n * eps**2 >= L * (2 * s2 + 2 * b * eps / 3) - 1e-9
    n2 = sample_size_maurer(0.05, s2, q, g)
    assert maurer_upper_radius(n2, s2, q, g) <= 0.05 < maurer_upper_radius(n2 - 1, s2, q, g)
