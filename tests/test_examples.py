"""Permanent regression tests for the two exact examples of the research prompt."""
from fractions import Fraction as F
from itertools import product

from heterobo.identifiability import control_world, heterogeneous_world, joint_cost_law, minimax_error_two_worlds
from heterobo.importance import overlap_exceedance, proposal_moments
from heterobo.worlds import Leaf, Read, TreePolicy, World, check_q, mask_risks, uniform_pmf


def reference_risk(mask, control=False):  # verbatim from Section 6 of the prompt
    count = 0
    for u, x1, x2, z1, z2 in product(range(2), *[range(6)] * 4):
        x = (x1, x2)
        z = (z1, z2)
        y = tuple(a if keep else b for a, b, keep in zip(x, z, mask))
        cost_a = int(x[u] >= 3)
        index = 1 - u if control else u
        cost_b = int(y[index] == 3 * u)
        count += int(cost_b > cost_a)
    return F(count, 2 * 6**4)


def test_section6_counterexample():
    H, C = mask_risks(heterogeneous_world()), mask_risks(control_world())
    expected = {(0, 0): (F(1, 12), F(1, 12)), (0, 1): (F(1, 24), F(1, 12)),
                (1, 0): (F(1, 8), F(1, 12)), (1, 1): (F(1, 12), F(1, 12))}
    for m, (h, c) in expected.items():
        assert H[m] == h == reference_risk(m) and C[m] == c == reference_risk(m, True)


def test_section6_same_joint_law_every_scalar_level():
    for r in (F(0), F(1, 5), F(1, 2), F(4, 5), F(1)):
        assert joint_cost_law(heterogeneous_world(), r) == joint_cost_law(control_world(), r)


def test_minimax_error_half():
    assert min(minimax_error_two_worlds(F(i, 100)) for i in range(101)) == F(1, 2)


def _tree(first, b0, other, R=3):
    return TreePolicy({0: Read(first, {v: Read(b0 if v == 0 else other, {w: Leaf(w) for w in range(R)})
                                       for v in range(R)})})


def test_section12_trees():
    w = World([uniform_pmf(3)] * 3, {0: F(1)}, _tree(0, 1, 2), _tree(1, 0, 2), q=2)
    assert check_q(w)
    table = {(0, 0): (F(1, 3), F(8, 27), F(11, 27)), (0, 1): (F(5, 27), F(5, 27), F(8, 27)),
             (1, 0): (F(1, 3), F(7, 27), F(10, 27)), (1, 1): (F(4, 27), F(4, 27), F(7, 27))}
    a = mask_risks(w)
    mom = proposal_moments(w, F(1, 2), depth=1)
    for m, (risk, lo, up) in table.items():
        assert a[m] == risk == mom[m].a_is
        assert mom[m].lower == lo and mom[m].upper == up
        assert mom[m].mean_w == 1 and mom[m].second_w == F(19, 12)
        assert up - lo == overlap_exceedance(w, m, 1)
