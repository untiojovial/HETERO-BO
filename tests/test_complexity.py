"""Phase 4 — exact tests: variable elimination solver and the IS lower bound."""
import itertools
import random
from fractions import Fraction as F

import numpy as np

from heterobo.branch_bound import brute_force, evaluate
from heterobo.complexity import induced_width, is_second_moment_lower_bound, ve_maximize


def test_ve_matches_brute_force():
    rng = np.random.default_rng(5)
    for _ in range(150):
        n, q = rng.integers(1, 25), rng.integers(1, 10)
        W0 = rng.choice([2 / 11, 2.0, 1.0], size=(n, q))
        W1 = np.where(rng.random((n, q)) < 0.4, W0, rng.choice([20 / 11, 0.0, 1.0], size=(n, q)))
        c = rng.random(n)
        r = ve_maximize(c, W0, W1)
        bf, _ = brute_force(c, W0, W1)
        assert abs(r.value - bf) < 1e-9 and abs(evaluate(c, W0, W1, r.argmax) - bf) < 1e-9
        assert r.induced_width == induced_width(c, W0, W1)


def test_banded_scopes_have_small_width():
    rng = np.random.default_rng(6)
    q, d, n = 40, 4, 300
    W0, W1 = np.ones((n, q)), np.ones((n, q))
    for i in range(n):
        s = rng.integers(0, q - d + 1)
        W0[i, s:s + d], W1[i, s:s + d] = 2.0, 0.0
    assert induced_width(np.ones(n), W0, W1) <= d - 1


def test_is_lower_bound_any_adaptive_proposal():
    rnd = random.Random(3)
    for _ in range(20):
        R, d = rnd.randint(2, 3), rnd.randint(1, 3)
        prop = {}

        def gen(t, hist):
            if t == d:
                return
            for x in range(R):
                w = [rnd.randint(1, 5) for _ in range(R)]
                prop[hist + ((x, -1),)] = [F(v, sum(w)) for v in w]
                for y in range(R):
                    gen(t + 1, hist + ((x, y),))

        gen(0, ())
        val, vd = is_second_moment_lower_bound(R, d, prop)
        assert val >= vd
        val_half, _ = is_second_moment_lower_bound(R, d, {})
        assert val_half == vd                                     # the half mixture attains the bound
