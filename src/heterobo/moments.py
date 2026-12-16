"""Second moments of the local weights and the minimax proposal (Section 9).

For a single shared revelation with reference value ``x`` (mass ``pi = P(x)``) the two targets are
``delta_x`` (keep) and ``P`` (refresh).  For a proposal ``Q`` with ``Q(x) = p``:

    V_1(Q) = E_Q[(d delta_x / dQ)^2] = 1 / p
    V_0(Q) = E_Q[(dP / dQ)^2]       = pi^2 / p + sum_{y != x} P(y)^2 / Q(y)  >=  pi^2/p + (1-pi)^2/(1-p)

(Cauchy-Schwarz, equality iff ``Q(y) ∝ P(y)`` off ``x``).  Over *all* proposals the minimax value of
``max(V_0, V_1)`` is ``2 / (1 + pi)``, attained uniquely at ``Q = (delta_x + P) / 2`` (Proposition 9.1
in docs/MATH_PHASE1_2.md).  For uniform ``P`` on ``R`` values this is ``v_R = 2R / (R + 1)``.
"""

from __future__ import annotations

from fractions import Fraction


def v0_mixture(lam: Fraction, pi: Fraction) -> Fraction:
    """``V_0`` for ``Q = lam delta_x + (1 - lam) P``."""
    p = lam + (1 - lam) * pi
    return pi**2 / p + (1 - pi) / (1 - lam)


def v1_mixture(lam: Fraction, pi: Fraction) -> Fraction:
    return 1 / (lam + (1 - lam) * pi)


def v0_reduced(p: Fraction, pi: Fraction) -> Fraction:
    """Smallest ``V_0`` among proposals with ``Q(x) = p``: ``pi^2/p + (1-pi)^2/(1-p)``."""
    return pi**2 / p + (1 - pi) ** 2 / (1 - p)


def minimax_point(pi: Fraction) -> tuple[Fraction, Fraction, Fraction]:
    """``(p*, lambda*, V*) = ((1 + pi)/2, 1/2, 2/(1 + pi))``."""
    p = (1 + Fraction(pi)) / 2
    return p, Fraction(1, 2), 2 / (1 + Fraction(pi))


def v_uniform(R: int) -> Fraction:
    """``v_R = 2R/(R+1)``."""
    return Fraction(2 * R, R + 1)


def minimax_value_bruteforce(pi: Fraction, grid: int = 2000) -> tuple[float, float]:
    """Numerical check over ``p`` in a fine grid of the reduced problem: returns ``(argmin p, value)``."""
    best = (0.0, float("inf"))
    for i in range(1, grid):
        p = Fraction(i, grid)
        val = float(max(v0_reduced(p, Fraction(pi)), 1 / p))
        if val < best[1]:
            best = (float(p), val)
    return best
