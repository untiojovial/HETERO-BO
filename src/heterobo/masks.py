"""Masks, multiaffine harm polynomials and their diagonal (scalar) restriction.

A *mask* is a binary word ``m in {0,1}^q``: ``m[t] = 1`` keeps the reference value at the
``t``-th influential revelation of the candidate, ``m[t] = 0`` refreshes it.  Under independent
coins ``M_t ~ Bernoulli(rho_t)`` the heterogeneous harm is the multiaffine polynomial

    H(rho) = sum_m a_m prod_t rho_t^{m_t} (1 - rho_t)^{1 - m_t}           (Theorem 1)

and its diagonal ``h(rho) = H(rho, ..., rho)`` is the Bernstein polynomial with coefficients
``b_k = mean{a_m : |m| = k}`` (Section 5.1).  Everything here is exact when the inputs are
``fractions.Fraction``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction
from itertools import product
from math import comb
from typing import Any, TypeVar

Mask = tuple[int, ...]
Num = TypeVar("Num", Fraction, float)


def all_masks(q: int) -> list[Mask]:
    """All ``2**q`` masks in lexicographic order (``(0,...,0)`` first)."""
    if q < 0:
        raise ValueError("q must be non-negative")
    return [tuple(m) for m in product((0, 1), repeat=q)]


def weight(mask: Mask) -> int:
    """Hamming weight: number of kept revelations."""
    return sum(mask)


def mask_probability(mask: Mask, rho: Sequence[Fraction] | Sequence[float]) -> Fraction | float:
    """``prod_t rho_t^{m_t} (1-rho_t)^{1-m_t}``: probability of a mask under independent coins."""
    if len(mask) != len(rho):
        raise ValueError("mask and rho must have the same length")
    out: Fraction | float = Fraction(1) if all(isinstance(r, Fraction) for r in rho) else 1.0
    for m, r in zip(mask, rho):
        rr: Any = r
        out = out * (rr if m else 1 - rr)
    return out


def multiaffine(coeffs: Mapping[Mask, Fraction] | Mapping[Mask, float],
                rho: Sequence[Fraction] | Sequence[float]) -> Fraction | float:
    """Evaluate ``H(rho) = sum_m a_m P(M = m)`` (Theorem 1)."""
    total: Fraction | float = 0
    for m, a in coeffs.items():
        total = total + a * mask_probability(m, rho)
    return total


def diagonal_coefficients(coeffs: Mapping[Mask, Fraction]) -> list[Fraction]:
    """Stratum means ``b_k = binom(q,k)^{-1} sum_{|m|=k} a_m`` (Bernstein coefficients of h)."""
    q = _q_of(coeffs)
    sums = [Fraction(0)] * (q + 1)
    for m, a in coeffs.items():
        sums[weight(m)] += Fraction(a)
    return [s / comb(q, k) for k, s in enumerate(sums)]


def bernstein(b: Sequence[Fraction] | Sequence[float], rho: Fraction | float) -> Fraction | float:
    """``sum_k binom(q,k) rho^k (1-rho)^{q-k} b_k``."""
    q = len(b) - 1
    total: Any = 0
    r: Any = rho
    for k, bk in enumerate(b):
        coef: Any = bk
        total = total + comb(q, k) * r**k * (1 - r) ** (q - k) * coef
    out: Fraction | float = total
    return out


def vertex_extrema(coeffs: Mapping[Mask, Fraction]) -> tuple[Fraction, Fraction]:
    """``(min_m a_m, max_m a_m)`` = ``(min, max)`` of H over the cube (Theorem 2)."""
    vals = list(coeffs.values())
    return min(vals), max(vals)


def box_vertices(lower: Sequence[Fraction], upper: Sequence[Fraction]) -> Iterable[tuple[Fraction, ...]]:
    """Vertices of the box ``prod_t [l_t, u_t]``."""
    for bits in product((0, 1), repeat=len(lower)):
        yield tuple(u if b else l for b, l, u in zip(bits, lower, upper))


def box_extrema(coeffs: Mapping[Mask, Fraction], lower: Sequence[Fraction],
                upper: Sequence[Fraction]) -> tuple[Fraction, Fraction]:
    """Extrema of H over a box: attained at the box vertices (Theorem 2, general box)."""
    vals = [Fraction(multiaffine(coeffs, v)) for v in box_vertices(lower, upper)]
    return min(vals), max(vals)


def diagonal_kernel_dimension(q: int) -> int:
    """Dimension of the kernel of ``a -> (b_0..b_q)`` on ``R^{2^q}``: ``2^q - q - 1``."""
    return int(2**q) - q - 1


def _q_of(coeffs: Mapping[Mask, object]) -> int:
    lengths = {len(m) for m in coeffs}
    if len(lengths) != 1:
        raise ValueError("all masks must have the same length")
    q = int(lengths.pop())
    if len(coeffs) != 2**q:
        raise ValueError("coefficients must be given for all 2**q masks")
    return q
