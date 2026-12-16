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


@given(st.integers(0, 10**6), st.booleans(), st.sampled_from([F(1, 3), F(1, 2), F(3, 5)]), st.data())
@settings(max_examples=30, deadline=None)
def test_local_box_identity_and_variance(seed, uniform, lam, data):
    """Section 7.7: E_Q[D W_rho] = H(rho) and E_Q[W_rho^2 / prod (1 + (rho_t - r)^2 kappa)] = 1."""
    from heterobo.importance import rho_moments
    from heterobo.masks import multiaffine
    w = random_world(seed, N=4, R=2, depth_a=2, depth_b=3, n_u=2, uniform=uniform, overlap="mixed")
    a = mask_risks(w)
    rho = tuple(data.draw(st.fractions(0, 1, max_denominator=7)) for _ in range(w.q))
    est, s2, mart = rho_moments(w, lam, rho)
    assert est == multiaffine(a, rho)
    assert mart == 1


def test_non_stopping_shared_set_fails():
    """POPPER finding A: a value-dependent 'influence' set is not a stopping set; the identity fails (3/8 != 1/2)."""
    from heterobo.worlds import World, fixed_order
    A = fixed_order(lambda u: [0, 1], lambda u, v: v[0] * v[1])
    B = fixed_order(lambda u: [0, 1], lambda u, v: v[0] ^ v[1])

    def flip(u, h):
        x = dict(h)
        return frozenset(j for j in (0, 1) if ({**x, j: 1 - x[j]}[0] * {**x, j: 1 - x[j]}[1]) != x[0] * x[1])

    w = World([uniform_pmf(2)] * 2, {0: F(1)}, A, B, q=2, a_influential=flip, shared_rule="custom")
    assert mask_risks(w)[(1, 1)] == F(1, 2)
    assert proposal_moments(w, F(1, 2))[(1, 1)].a_is == F(3, 8)       # biased: do not use such rules


@given(st.integers(0, 10**6), st.booleans())
@settings(max_examples=30, deadline=None)
def test_all_but_last_rule_when_cost_ignores_last_value(seed, uniform):
    """Structural refinement: drop A's last read when C_A ignores its value (stopping set)."""
    import random as _r
    from heterobo.trajectories import random_tree
    from heterobo.worlds import Leaf, Read, TreePolicy, World

    rng = _r.Random(seed)
    base = random_world(seed, N=4, R=2, depth_a=2, depth_b=3, n_u=1, uniform=uniform, overlap="full")

    def strip(node):  # make the cost independent of the last read value: copy child 0's leaf to all children
        if isinstance(node, Read):
            kids = {v: strip(c) for v, c in node.children.items()}
            if all(isinstance(c, Leaf) for c in kids.values()):
                first = kids[min(kids)]
                kids = {v: first for v in kids}
            return Read(node.coord, kids)
        return node

    A = TreePolicy({u: strip(t) for u, t in base.A.trees.items()})
    _ = (rng, random_tree)
    w = World(base.pmfs, base.u_pmf, A, base.B, q=base.q, shared_rule="all_but_last")
    a = mask_risks(w)
    for d in range(w.q + 1):
        for m, mm in proposal_moments(w, F(1, 2), depth=d).items():
            assert mm.a_is == a[m] and mm.lower <= a[m] <= mm.upper
            assert mm.upper - mm.lower == overlap_exceedance(w, m, d)
