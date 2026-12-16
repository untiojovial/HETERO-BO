"""Certification pipeline: episode records under the overlap proposal -> certificates for R_het.

Records (one row per episode, ``q`` influential slots of B): harm ``D`` in {0,1} and the local weight pairs
``(W0, W1)`` at every slot (1 at non-shared slots).  Certificates (docs/MATH_PHASE1_2.md §7, docs/COMPLEXITY_PHASE4.md):

* ``global_certificate``: valid upper bound of ``R_het = max_m a_m`` over the whole cube, truncated at depths
  ``d`` in a fixed grid (no assumption on the overlap), Maurer radius at the fixed maximizing mask, union over
  the grid only.
* ``box_certificate``: valid upper bound of ``sup H`` over ``prod_t [r - eta, r + eta]`` (proposal centre
  ``r = lambda``) for each ``eta`` in a grid, and a two-sided interval (Bernstein with union over vertices).
* ``maximize``: exact maximum of the product-sum estimate by variable elimination when the induced width is
  small, otherwise certified branch and bound (interval ``[lower, upper]``, never a heuristic value).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from .branch_bound import maximize as bb_maximize
from .complexity import induced_width, ve_maximize

MAX_VE_WIDTH = 20


@dataclass
class Records:
    D: np.ndarray            # (n,) harm indicators
    W0: np.ndarray           # (n, q) refresh weights (1 at non-shared slots)
    W1: np.ndarray           # (n, q) keep weights   (1 at non-shared slots)
    lam: float = 0.5         # proposal keep probability at shared slots

    def __post_init__(self) -> None:
        self.D = np.asarray(self.D, float)
        self.W0 = np.asarray(self.W0, float)
        self.W1 = np.asarray(self.W1, float)
        if self.W0.shape != self.W1.shape or self.W0.shape[0] != self.D.shape[0]:
            raise ValueError("inconsistent record shapes")
        if (self.D < 0).any() or (self.D > 1).any() or (self.W0 < 0).any() or (self.W1 < 0).any():
            raise ValueError("harm must lie in [0,1] and weights must be non-negative")

    @property
    def n(self) -> int:
        return int(self.D.shape[0])

    @property
    def q(self) -> int:
        return int(self.W0.shape[1])

    @property
    def shared(self) -> np.ndarray:
        out: np.ndarray = (self.W0 != 1) | (self.W1 != 1)
        return out

    @classmethod
    def from_coincidences(cls, D: np.ndarray, shared: np.ndarray, coinc: np.ndarray, R: int) -> "Records":
        """Uniform marginals on ``R`` values, ``lambda = 1/2`` (Section 8.3 weights)."""
        S, C = np.asarray(shared, bool), np.asarray(coinc, bool)
        W0 = np.where(S, np.where(C, 2 / (R + 1), 2.0), 1.0)
        W1 = np.where(S, np.where(C, 2 * R / (R + 1), 0.0), 1.0)
        return cls(np.asarray(D, float), W0, W1, 0.5)


@dataclass
class MaxResult:
    lower: float
    upper: float
    argmax: tuple[int, ...]
    method: str
    width: int


def maximize(c: np.ndarray, W0: np.ndarray, W1: np.ndarray, max_nodes: int = 200000) -> MaxResult:
    w = induced_width(c, W0, W1)
    if w <= MAX_VE_WIDTH:
        r = ve_maximize(c, W0, W1)
        hi = r.value * (1 + 1e-12) + 1e-15
        return MaxResult(r.value, hi, r.argmax, "variable_elimination", w)
    b = bb_maximize(c, W0, W1, max_nodes=max_nodes)
    return MaxResult(b.lower, b.upper, b.argmax, "branch_and_bound" + ("" if b.complete else "_interrupted"), w)


def truncated_rows(rec: Records, d: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Rows of the truncated upper estimator ``W^{(d)} [D 1{M<=d} + 1{M>d}]`` (Theorem 6)."""
    S = rec.shared
    M = S.sum(1)
    rank = np.cumsum(S, axis=1)
    cut = S & (rank > d)
    W0 = np.where(cut, 1.0, rec.W0)
    W1 = np.where(cut, 1.0, rec.W1)
    c = np.where(M > d, 1.0, rec.D) / rec.n
    return c, W0, W1


def maurer_radius(n: int, s2: float, gamma: float, variants: int) -> float:
    return math.sqrt(2 * s2 * math.log(variants / gamma) / n)


def bernstein_radius_union(n: int, s2: float, b: float, n_targets_log2: int, gamma: float, variants: int) -> float:
    L = n_targets_log2 * math.log(2) + math.log(2 * variants / gamma)
    return math.sqrt(2 * s2 * L / n) + 2 * b * L / (3 * n)


@dataclass
class Certificate:
    value: float                       # valid upper bound (clipped to [0, 1])
    details: dict[str, dict[str, float | str | bool]] = field(default_factory=dict)


def global_certificate(rec: Records, gamma: float, depths: Sequence[int], v: float) -> Certificate:
    """``R_het <= max_m hat U^{(d)}_m + sqrt(2 v^d log(K/gamma)/n)`` for every ``d`` in ``depths``; best value
    reported (valid because of the union over the ``K = len(depths)`` pre-specified depths)."""
    K = len(depths)
    det: dict[str, dict[str, float | str | bool]] = {}
    best = 1.0
    for d in depths:
        c, W0, W1 = truncated_rows(rec, d)
        mx = maximize(c, W0, W1)
        r = maurer_radius(rec.n, v**d, gamma, K)
        val = min(1.0, mx.upper + r)
        det[str(d)] = dict(max_upper=mx.upper, max_lower=mx.lower, radius=r, value=val, method=mx.method)
        best = min(best, val)
    return Certificate(best, det)


def box_certificate(rec: Records, gamma: float, etas: Sequence[float], kappa: float, pi_min: float,
                    max_overlap: int | None = None) -> dict[str, dict[str, float | str]]:
    """For each ``eta``: validity upper bound ``U`` of ``sup_box H`` and a two-sided interval ``[L, U]``
    (``P(L <= sup <= U) >= 1 - 2 gamma`` over the grid)."""
    r0 = rec.lam
    d = rec.q if max_overlap is None else max_overlap
    K = len(etas)
    c = rec.D / rec.n
    out: dict[str, dict[str, float | str]] = {}
    for eta in etas:
        lo, hi = max(0.0, r0 - eta), min(1.0, r0 + eta)
        V0 = lo * rec.W1 + (1 - lo) * rec.W0
        V1 = hi * rec.W1 + (1 - hi) * rec.W0
        mx = maximize(c, V0, V1)
        s2 = (1 + kappa * eta**2) ** d
        b = box_slot_bound(pi_min, r0, eta) ** d          # a-priori weight range (not data-dependent)
        U = min(1.0, mx.upper + maurer_radius(rec.n, s2, gamma, K))
        L = max(0.0, mx.lower - bernstein_radius_union(rec.n, s2, max(b, 1.0), rec.q, gamma, K))
        out[str(eta)] = dict(U=U, L=L, max_hat=mx.lower, method=mx.method)
    return out


def box_slot_bound(pi_min: float, r: float, eta: float) -> float:
    """Largest possible local weight ``rho w(1) + (1-rho) w(0)`` with ``|rho - r| <= eta`` when every reference
    value has mass ``>= pi_min``: at a coincidence ``(rho + (1-rho) pi)/(r + (1-r) pi)``, otherwise
    ``(1-rho)/(1-r)``; both maximal at ``pi = pi_min`` (coincidence) or independent of ``pi``."""
    best = 0.0
    for rho in (max(0.0, r - eta), min(1.0, r + eta)):
        for pi in (pi_min, 1.0):
            best = max(best, (rho + (1 - rho) * pi) / (r + (1 - r) * pi))
        best = max(best, (1 - rho) / (1 - r))
    return best


def box_slot_bound_uniform(R: int, r: float, eta: float) -> float:
    return box_slot_bound(1 / R, r, eta)


def kappa(pi: float, r: float = 0.5) -> float:
    """``kappa(pi, r)`` of Section 7.7 (decreasing in ``pi``: use the smallest reference mass)."""
    return (1 - pi) ** 2 / (r + (1 - r) * pi) + (1 - pi) / (1 - r)


def kappa_uniform(R: int, r: float = 0.5) -> float:
    """``kappa(pi = 1/R, r)`` of Section 7.7."""
    pi = 1 / R
    return (1 - pi) ** 2 / (r + (1 - r) * pi) + (1 - pi) / (1 - r)
