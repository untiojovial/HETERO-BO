"""Phase 3: reuse of one proposal sample for chronological, spatial and adaptive (predictable) couplings."""
import hashlib
from fractions import Fraction as F

from hypothesis import given, settings, strategies as st

from heterobo.importance import proposal_moments
from heterobo.masks import all_masks
from heterobo.reuse import is_moments, rule_risk
from heterobo.trajectories import random_world
from heterobo.worlds import mask_risks, spatial_mask_risk


def _hash_rule(salt):
    def rule(slot, j, hist):
        return int(hashlib.sha256(repr((salt, slot, j, hist)).encode()).digest()[0] & 1)
    return rule


@given(st.integers(0, 10**6), st.booleans(), st.sampled_from([F(1, 3), F(1, 2)]))
@settings(max_examples=25, deadline=None)
def test_reuse_chronological_spatial_adaptive(seed, uniform, lam):
    w = random_world(seed, N=4, R=2, depth_a=2, depth_b=3, n_u=2, uniform=uniform, overlap="mixed")
    a = mask_risks(w)
    for m in all_masks(w.q):                                    # chronological (consistency with importance.py)
        est, mw, _ = is_moments(w, lambda s, j, h, m=m: m[s], lam)
        assert est == a[m] == proposal_moments(w, lam)[m].a_is and mw == 1
    for s in all_masks(w.N):                                    # spatial masks
        est, mw, _ = is_moments(w, lambda t, j, h, s=s: s[j], lam)
        assert est == spatial_mask_risk(w, s) and mw == 1
    for salt in range(4):                                       # adaptive predictable masks
        rule = _hash_rule((seed, salt))
        est, mw, _ = is_moments(w, rule, lam)
        assert est == rule_risk(w, rule) and mw == 1


@given(st.integers(0, 10**6))
@settings(max_examples=15, deadline=None)
def test_full_is_is_unbiased_but_not_better(seed):
    """Ablation: mixing at every revelation is also unbiased, and its worst-case second moment is never smaller."""
    w = random_world(seed, N=3, R=3, depth_a=2, depth_b=3, overlap="mixed")
    a = mask_risks(w)
    worst_overlap = worst_full = F(0)
    for m in all_masks(w.q):
        e1, _, s1 = is_moments(w, lambda t, j, h, m=m: m[t])
        e2, _, s2 = is_moments(w, lambda t, j, h, m=m: m[t], full_is=True)
        assert e1 == e2 == a[m]
        worst_overlap, worst_full = max(worst_overlap, s1), max(worst_full, s2)
    assert worst_overlap <= worst_full
