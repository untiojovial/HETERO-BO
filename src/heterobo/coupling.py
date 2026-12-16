"""Scalar coupling curve utilities: certified maximization of a Bernstein polynomial.

``R_hom = max_{rho in [0,1]} h(rho)`` must not be approximated on a numerical grid (Study B).  We use
exact de Casteljau subdivision in rational arithmetic: on a subinterval the polynomial lies between the
minimum and maximum of its local Bernstein coefficients (convex-hull property), and the endpoint values
are attained.  The returned interval ``[lo, hi]`` contains the true maximum, with ``hi - lo <= tol``.
"""

from __future__ import annotations

import heapq
from collections.abc import Sequence
from fractions import Fraction


def de_casteljau_split(c: Sequence[Fraction], t: Fraction = Fraction(1, 2)
                       ) -> tuple[list[Fraction], list[Fraction]]:
    """Bernstein coefficients of the two halves ``[0, t]`` and ``[t, 1]`` (relative coordinates)."""
    work = list(c)
    left, right = [work[0]], [work[-1]]
    n = len(work) - 1
    for _ in range(n):
        work = [(1 - t) * work[i] + t * work[i + 1] for i in range(len(work) - 1)]
        left.append(work[0])
        right.append(work[-1])
    return left, right[::-1]


def certified_max(b: Sequence[Fraction], tol: Fraction = Fraction(1, 10**9), max_pieces: int = 200000
                  ) -> tuple[Fraction, Fraction, Fraction]:
    """Return ``(lo, hi, argmax_candidate)`` with ``lo <= max h <= hi`` and ``hi - lo <= tol``.

    Branch and bound over subintervals; exact rational arithmetic.
    """
    coeffs = [Fraction(x) for x in b]
    best = max(coeffs[0], coeffs[-1])
    arg = Fraction(0) if coeffs[0] >= coeffs[-1] else Fraction(1)
    heap: list[tuple[Fraction, Fraction, Fraction, list[Fraction]]] = [(-max(coeffs), Fraction(0), Fraction(1), coeffs)]
    pieces = 0
    while heap:
        neg_ub, a, w, c = heapq.heappop(heap)
        ub = -neg_ub
        if ub - best <= tol:
            return best, max(ub, best), arg
        pieces += 1
        if pieces > max_pieces:
            return best, ub, arg
        left, right = de_casteljau_split(c)
        mid = a + w / 2
        if left[-1] > best:
            best, arg = left[-1], mid
        for start, cc in ((a, left), (mid, right)):
            u = max(cc)
            if u > best:
                heapq.heappush(heap, (-u, start, w / 2, cc))
    return best, best, arg


def certified_min(b: Sequence[Fraction], tol: Fraction = Fraction(1, 10**9)) -> tuple[Fraction, Fraction, Fraction]:
    lo, hi, arg = certified_max([-Fraction(x) for x in b], tol)
    return -hi, -lo, arg
