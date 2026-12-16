"""Certified maximization of a sum of non-negative rank-one products over the Boolean cube (Section 13).

    F(m) = sum_i c_i prod_t w_{i t}(m_t),     c_i >= 0,  w_{i t}(0), w_{i t}(1) >= 0.

The importance-sampling estimate ``hat H(m) = (1/n) sum_i D_i W_{i,m}`` has this form.  For a partial
assignment ``m_S`` the bound

    U(m_S) = sum_i c_i prod_{t in S} w_{i t}(m_t) prod_{t not in S} max(w_{i t}(0), w_{i t}(1))

dominates ``F`` on every completion (all factors are non-negative).  Best-first branch and bound with
this bound is exact when it terminates and, when interrupted, returns ``lower <= max F <= upper`` where
``lower`` is the value of a feasible vertex and ``upper`` the largest open bound: never a heuristic value.

Floating-point evaluation: the returned upper bound is inflated by a relative ``1e-12`` and an absolute
``1e-15`` to absorb rounding (the products have at most ``q`` factors).  An exact rational mode is
available for validation (``exact=True``).
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Sequence

import numpy as np


@dataclass
class BBResult:
    lower: float
    upper: float
    argmax: tuple[int, ...]
    nodes: int
    complete: bool


def evaluate(c: np.ndarray, W0: np.ndarray, W1: np.ndarray, m: Sequence[int]) -> float:
    mm = np.asarray(m, bool)
    factors = np.where(mm[None, :], W1, W0)
    return float(c @ factors.prod(axis=1))


def brute_force(c: np.ndarray, W0: np.ndarray, W1: np.ndarray) -> tuple[float, tuple[int, ...]]:
    q = W0.shape[1]
    best, arg = -1.0, tuple[int, ...]()
    for m in product((0, 1), repeat=q):
        v = evaluate(c, W0, W1, m)
        if v > best:
            best, arg = v, m
    return best, arg


def maximize(c_in: Sequence[float] | np.ndarray, W0_in: Sequence[Sequence[float]] | np.ndarray,
             W1_in: Sequence[Sequence[float]] | np.ndarray, max_nodes: int = 10**6, tol: float = 0.0) -> BBResult:
    c = np.asarray(c_in, float)
    W0 = np.asarray(W0_in, float)
    W1 = np.asarray(W1_in, float)
    if (c < 0).any() or (W0 < 0).any() or (W1 < 0).any():
        raise ValueError("coefficients and weights must be non-negative")
    keep = c > 0                                  # drop zero rows (D_i = 0)
    c, W0, W1 = c[keep], W0[keep], W1[keep]
    n, q = W0.shape
    if n == 0:
        return BBResult(0.0, 0.0, (0,) * q, 0, True)
    Wmax = np.maximum(W0, W1)
    # static variable order: largest total separation first
    sep = (c[:, None] * np.abs(W1 - W0) * _others_max(Wmax)).sum(axis=0)
    order = list(np.argsort(-sep))

    def bound(prefix_prod: np.ndarray, depth: int) -> float:
        rest = Wmax[:, order[depth:]].prod(axis=1) if depth < q else np.ones(n)
        return float(c @ (prefix_prod * rest))

    # incumbent: greedy completion by coordinate-wise best choice
    def greedy() -> tuple[int, ...]:
        m = [0] * q
        for t in order:
            m[t] = 0
            v0 = evaluate(c, W0, W1, m)
            m[t] = 1
            v1 = evaluate(c, W0, W1, m)
            m[t] = 1 if v1 >= v0 else 0
        return tuple(m)

    best_m = greedy()
    best = evaluate(c, W0, W1, best_m)
    root = np.ones(n)
    heap: list[tuple[float, int, int, tuple[int, ...], np.ndarray]] = []
    counter = 0
    heapq.heappush(heap, (-bound(root, 0), counter, 0, (), root))
    nodes = 0
    while heap:
        negub, _, depth, assign, pp = heapq.heappop(heap)
        ub = -negub
        if ub <= best * (1 + tol) + 1e-300:
            heap.clear()
            break
        nodes += 1
        if nodes > max_nodes:
            heapq.heappush(heap, (negub, counter, depth, assign, pp))
            upper = max(-heap[0][0], best)
            return BBResult(best, _inflate(upper), best_m, nodes, False)
        t = order[depth]
        for bit, Wt in ((1, W1[:, t]), (0, W0[:, t])):
            child = pp * Wt
            a2 = assign + (bit,)
            if depth + 1 == q:
                m = [0] * q
                for k, b in enumerate(a2):
                    m[order[k]] = b
                v = float(c @ child)
                if v > best:
                    best, best_m = v, tuple(m)
                continue
            ub2 = bound(child, depth + 1)
            if ub2 > best:
                counter += 1
                heapq.heappush(heap, (-ub2, counter, depth + 1, a2, child))
    return BBResult(best, _inflate(best), best_m, nodes, True)


def _others_max(Wmax: np.ndarray) -> np.ndarray:
    total = Wmax.prod(axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(Wmax > 0, total / Wmax, 0.0)
    return out


def _inflate(x: float) -> float:
    return x * (1 + 1e-12) + 1e-15


def maximize_exact(c: Sequence[Fraction], W0: Sequence[Sequence[Fraction]], W1: Sequence[Sequence[Fraction]]
                   ) -> tuple[Fraction, tuple[int, ...]]:
    """Exact rational brute force (validation of small instances)."""
    q = len(W0[0])
    best, arg = Fraction(-1), tuple[int, ...]()
    for m in product((0, 1), repeat=q):
        v = Fraction(0)
        for ci, r0, r1 in zip(c, W0, W1):
            p = Fraction(ci)
            for t in range(q):
                p *= r1[t] if m[t] else r0[t]
            v += p
        if v > best:
            best, arg = v, m
    return best, arg
