"""Phase 4: computational structure (treewidth) and the statistical lower bound for IS.

* ``ve_maximize``: exact ``max_m sum_i c_i prod_{t in S_i} w_it(m_t)`` by variable elimination (max-sum) on the
  additive factor graph whose factors are the episodes (scope = shared slots of the episode).  Episodes with
  identical scope are merged first.  Cost ``O(#factors * 2^(w+1))`` with ``w`` the induced width of the
  elimination order (min-fill heuristic); returns the value, an argmax and ``w``.
* ``is_second_moment_lower_bound``: exact check of Theorem L1 for arbitrary adaptive per-revelation proposals.
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

import numpy as np


@dataclass
class VEResult:
    value: float
    argmax: tuple[int, ...]
    induced_width: int
    n_factors: int
    max_table: int


def build_factors(c: np.ndarray, W0: np.ndarray, W1: np.ndarray, tol: float = 0.0
                  ) -> tuple[float, dict[tuple[int, ...], np.ndarray]]:
    """Merge episodes by scope.  Returns (constant, {scope: table}) with tables of shape (2,)*|scope|."""
    const = 0.0
    factors: dict[tuple[int, ...], np.ndarray] = {}
    for ci, r0, r1 in zip(c, W0, W1):
        if ci == 0:
            continue
        scope = tuple(int(t) for t in np.nonzero(np.abs(r0 - r1) > tol)[0])
        # slots with w0 == w1 contribute a constant factor
        k = float(ci) * float(np.prod([r0[t] for t in range(len(r0)) if t not in scope]))
        if not scope:
            const += k
            continue
        tab = np.full((2,) * len(scope), k)
        for pos, t in enumerate(scope):
            shape = [1] * len(scope)
            shape[pos] = 2
            tab = tab * np.array([r0[t], r1[t]]).reshape(shape)
        factors[scope] = factors.get(scope, 0) + tab
    return const, factors


def _min_fill_order(q: int, scopes: list[tuple[int, ...]]) -> list[int]:
    adj: dict[int, set[int]] = {t: set() for t in range(q)}
    for s in scopes:
        for a in s:
            adj[a] |= set(s) - {a}
    order, alive = [], set(range(q))
    while alive:
        def fill(v: int) -> int:
            nb = [u for u in adj[v] if u in alive]
            return sum(1 for a, b in itertools.combinations(nb, 2) if b not in adj[a])
        v = min(alive, key=lambda x: (fill(x), len([u for u in adj[x] if u in alive]), x))
        nb = [u for u in adj[v] if u in alive]
        for a, b in itertools.combinations(nb, 2):
            adj[a].add(b)
            adj[b].add(a)
        alive.remove(v)
        order.append(v)
    return order


def ve_maximize(c: Sequence[float] | np.ndarray, W0: Sequence[Sequence[float]] | np.ndarray,
                W1: Sequence[Sequence[float]] | np.ndarray) -> VEResult:
    c_ = np.asarray(c, float)
    W0_ = np.asarray(W0, float)
    W1_ = np.asarray(W1, float)
    q = W0_.shape[1]
    const, facs = build_factors(c_, W0_, W1_)
    n_factors = len(facs)
    pool: list[tuple[tuple[int, ...], np.ndarray]] = list(facs.items())
    order = _min_fill_order(q, [s for s, _ in pool])
    trace: list[tuple[int, tuple[int, ...], np.ndarray]] = []     # (var, scope of combined table, table)
    width, max_table = 0, 1
    for v in order:
        involved = [(s, t) for s, t in pool if v in s]
        pool = [(s, t) for s, t in pool if v not in s]
        if not involved:
            trace.append((v, (v,), np.zeros(2)))
            continue
        scope = tuple(sorted(set().union(*[set(s) for s, _ in involved])))
        width = max(width, len(scope) - 1)
        max_table = max(max_table, 2 ** len(scope))
        tab = np.zeros((2,) * len(scope))
        for s, t in involved:
            idx = [scope.index(x) for x in s]
            shape = [1] * len(scope)
            for k, i in enumerate(idx):
                shape[i] = 2
            # transpose t to sorted order of its own scope positions
            perm = np.argsort(idx)
            tab = tab + np.transpose(t, perm).reshape(shape)
        trace.append((v, scope, tab))
        vpos = scope.index(v)
        new_scope = tuple(x for x in scope if x != v)
        reduced = tab.max(axis=vpos)
        if new_scope:
            pool.append((new_scope, reduced))
        else:
            const += float(reduced)
    value = const + sum(float(t) for s, t in pool if not s)
    # backtrack the argmax in reverse elimination order
    m = [0] * q
    for v, scope, tab in reversed(trace):         # later-eliminated variables are already assigned
        index = tuple(slice(None) if x == v else m[x] for x in scope)
        m[v] = int(np.argmax(tab[index]))
    return VEResult(value, tuple(m), width, n_factors, max_table)


# ------------------------------------------------------------------------------- lower bound check (exact)
def is_second_moment_lower_bound(R: int, d: int, proposal: dict[tuple[tuple[int, int], ...], list[Fraction]],
                                 ) -> tuple[Fraction, Fraction]:
    """Exact ``(max_m E_Q[W_m^2], v^d)`` for ``d`` always-shared revelations with uniform marginals on ``R`` values.

    Reference values ``x_t`` are i.i.d. uniform; ``proposal[history]`` is the law of the next revealed value
    given the history of ``(x_t, y_t)`` pairs (arbitrary, adaptive).  Targets: ``y_t = x_t`` (keep) or uniform
    (refresh).  Missing histories default to the half mixture.
    """
    v = Fraction(2 * R, R + 1)
    best = Fraction(0)
    P = Fraction(1, R)
    for m in itertools.product((0, 1), repeat=d):
        def rec(t: int, hist: tuple[tuple[int, int], ...], w2: Fraction, prob: Fraction) -> Fraction:
            if t == d:
                return prob * w2
            tot = Fraction(0)
            for x in range(R):
                Q = proposal.get(hist + ((x, -1),))
                if Q is None:
                    Q = [Fraction(1, 2) * (1 if y == x else 0) + Fraction(1, 2) * P for y in range(R)]
                for y in range(R):
                    if Q[y] == 0:
                        continue
                    target = (1 if y == x else 0) if m[t] else P
                    tot += rec(t + 1, hist + ((x, y),), w2 * (Fraction(target) / Q[y]) ** 2, prob * P * Q[y])
            return tot
        best = max(best, rec(0, (), Fraction(1), Fraction(1)))
    return best, v**d


def induced_width(c: Sequence[float] | np.ndarray, W0: Sequence[Sequence[float]] | np.ndarray,
                  W1: Sequence[Sequence[float]] | np.ndarray) -> int:
    """Induced width of the min-fill elimination order (no tables are built)."""
    c_ = np.asarray(c, float)
    W0_ = np.asarray(W0, float)
    W1_ = np.asarray(W1, float)
    q = W0_.shape[1]
    _, facs = build_factors(c_, W0_, W1_)
    scopes = list(facs)
    order = _min_fill_order(q, scopes)
    adj: dict[int, set[int]] = {t: set() for t in range(q)}
    for s in scopes:
        for a in s:
            adj[a] |= set(s) - {a}
    alive, width = set(range(q)), 0
    for v in order:
        nb = [u for u in adj[v] if u in alive]
        width = max(width, len(nb))
        for a, b in itertools.combinations(nb, 2):
            adj[a].add(b)
            adj[b].add(a)
        alive.remove(v)
    return width
