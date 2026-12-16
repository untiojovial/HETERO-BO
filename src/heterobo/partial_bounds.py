"""Partial identification of R_het (Section 7).

* ``stratum_bounds``: what the scalar curve alone implies (Proposition 4, sharp in the algebraic class).
* ``crossing_bound``: ``R_het <= min(1, sqrt(2 p_0))`` under marginal invariance and conditional
  independence at full refresh (Section 7.1; proof in docs/MATH_PHASE1_2.md).  ``p_0 = h(0)`` is itself a
  point of the scalar curve.
* ``makarov_upper``: sharp upper bound of ``P(B - A > delta)`` over all couplings with given discrete
  marginals.  Every mask induces such a coupling, so ``R_het <= E_U[makarov_upper(F_A|U, F_B|U)]``; and
  ``makarov_upper <= sqrt(2 p_0)`` always (the crossing bound is dominated when marginals are known).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from fractions import Fraction
from math import comb


def stratum_bounds(b: Sequence[Fraction]) -> tuple[Fraction, Fraction]:
    """``(max_k b_k, max_k min(1, binom(q,k) b_k))``: sharp bounds on ``max_m a_m`` given only ``b``."""
    q = len(b) - 1
    return max(b), max(min(Fraction(1), comb(q, k) * bk) for k, bk in enumerate(b))


def stratum_extremal_coefficients(b: Sequence[Fraction]) -> list[list[Fraction]]:
    """For each stratum, coefficients in [0,1] with mean ``b_k`` maximizing the largest one (attains
    the upper bound of ``stratum_bounds``)."""
    q = len(b) - 1
    out = []
    for k, bk in enumerate(b):
        n = comb(q, k)
        mass = n * Fraction(bk)
        vals = []
        for _ in range(n):
            v = min(Fraction(1), mass)
            vals.append(v)
            mass -= v
        out.append(vals)
    return out


def crossing_bound(p0: float | Fraction) -> float:
    """``min(1, sqrt(2 p0))``."""
    return min(1.0, math.sqrt(2 * float(p0)))


def crossing_bound_conditional(p0_given_u: Mapping[object, Fraction], pu: Mapping[object, Fraction]) -> float:
    """``E_U[min(1, sqrt(2 p0(U)))]`` (tighter than ``crossing_bound(E p0)`` by Jensen)."""
    return float(sum(float(pu[u]) * crossing_bound(p) for u, p in p0_given_u.items()))


def independent_harm(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> Fraction:
    """``P(B' - A > delta)`` for independent ``A ~ fa``, ``B' ~ fb`` (discrete laws)."""
    return sum((pa * pb for a, pa in fa.items() for b, pb in fb.items() if b - a > delta), Fraction(0))


def makarov_upper(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> Fraction:
    """Sharp ``sup`` over couplings of ``P(B - A > delta)`` for finitely supported laws (Makarov).

    ``B <= w`` and ``A >= w - delta`` imply ``B - A <= delta``, hence
    ``P(B - A > delta) <= 1 - max(0, sup_w [F_B(w) - F_A((w - delta)^-)])``; the supremum is attained on
    the atoms of ``B`` (one-sided limits as in coupled-harm-bo FASE1_INFORME.md section 1(a)).  Sharpness
    is classical (Makarov 1981; Frank, Nelsen and Schweizer 1987) and is checked against an LP in tests.
    """
    atoms_b = sorted(fb)
    best = Fraction(0)
    # sup over w of F_B(w) - F_A((w - delta)^-), with w ranging over atoms of B and -inf
    for w in atoms_b:
        FB = sum((p for b, p in fb.items() if b <= w), Fraction(0))
        FA_left = sum((p for a, p in fa.items() if a < w - delta), Fraction(0))
        best = max(best, FB - FA_left)
    return 1 - best


def makarov_upper_lp(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> float:
    """Independent check of ``makarov_upper`` by linear programming (floating point)."""
    from scipy.optimize import linprog

    A = sorted(fa)
    B = sorted(fb)
    nA, nB = len(A), len(B)
    c = [-(1.0 if b - a > delta else 0.0) for a in A for b in B]
    Aeq, beq = [], []
    for i in range(nA):
        Aeq.append([1.0 if ii == i else 0.0 for ii in range(nA) for _ in range(nB)])
        beq.append(float(fa[A[i]]))
    for j in range(nB):
        Aeq.append([1.0 if jj == j else 0.0 for _ in range(nA) for jj in range(nB)])
        beq.append(float(fb[B[j]]))
    res = linprog(c, A_eq=Aeq, b_eq=beq, bounds=(0, None), method="highs")
    return float(-res.fun)
