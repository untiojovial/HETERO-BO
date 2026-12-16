"""Non-identifiability of heterogeneous safety from the scalar harm curve (Section 6, Theorem 3).

``heterogeneous_world()`` and ``control_world()`` are the two problems of Section 6: same scalar curve
``h(rho) = 1/12`` for every ``rho`` (indeed the same law of ``(C_A, C_B)`` for every scalar coupling level),
but ``R_het = 1/8 > 0.10`` in the first and ``R_het = 1/12 <= 0.10`` in the second.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from fractions import Fraction

from .masks import Mask, all_masks, bernstein, diagonal_coefficients
from .worlds import History, World, fixed_order, uniform_pmf


def _both_coords(u: int) -> list[int]:
    return [0, 1]


def heterogeneous_world() -> World:
    """``U ~ Ber(1/2)``; ``C_A = 1{X_U >= 3}``, ``C_B = 1{Y_U = 3U}``; both read coordinates 0, 1 in order."""
    A = fixed_order(_both_coords, lambda u, v: int(v[u] >= 3))
    B = fixed_order(_both_coords, lambda u, v: int(v[u] == 3 * u))
    return World([uniform_pmf(6)] * 2, {0: Fraction(1, 2), 1: Fraction(1, 2)}, A, B, q=2,
                 name="heterogeneous (Section 6)")


def control_world() -> World:
    """Same ``A``; ``B`` scores the *other* coordinate: ``C_B = 1{Y_{1-U} = 3U}``."""
    A = fixed_order(_both_coords, lambda u, v: int(v[u] >= 3))
    B = fixed_order(_both_coords, lambda u, v: int(v[1 - u] == 3 * u))
    return World([uniform_pmf(6)] * 2, {0: Fraction(1, 2), 1: Fraction(1, 2)}, A, B, q=2,
                 name="control (Section 6)")


def joint_cost_law(world: World, rho: Fraction) -> dict[tuple[Fraction, Fraction], Fraction]:
    """Law of ``(C_A, C_B)`` under the homogeneous chronological coupling at level ``rho``."""
    from .worlds import _tail_rule, runs_of_B

    out: dict[tuple[Fraction, Fraction], Fraction] = {}
    q = world.q
    for m in all_masks(q):
        pm = Fraction(1)
        for b in m:
            pm *= rho if b else 1 - rho
        if pm == 0:
            continue
        for u, pu in world.u_pmf.items():
            for pa, xk, ha in world.runs_of_A(u):
                ca = Fraction(world.A.cost(u, ha))
                for pb, hb, _ in runs_of_B(world, u, xk, _tail_rule(m, world.tail_keep)):
                    key = (ca, Fraction(world.B.cost(u, hb)))
                    out[key] = out.get(key, Fraction(0)) + pm * pu * pa * pb
    return out


def scalar_curve(risks: Mapping[Mask, Fraction]) -> Callable[[Fraction], Fraction]:
    b = diagonal_coefficients(risks)
    return lambda r: Fraction(bernstein(b, r))


def minimax_error_two_worlds(p_accept_given_curve: Fraction) -> Fraction:
    """Worst-case error of a (randomized) decision that only sees the common curve.

    In the unsafe world the error is ``P(accept)``; in the safe world it is ``1 - P(accept)``.  The
    maximum of the two is ``>= 1/2`` for every ``P(accept)``, with equality at ``1/2`` (Theorem 3).
    """
    p = Fraction(p_accept_given_curve)
    return max(p, 1 - p)
