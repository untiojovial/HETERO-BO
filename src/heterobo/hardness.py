"""Reductions from MAX-CUT (Section 13.3).

Problem 2 (estimator with admissible weights).  Given episode records produced by the overlap estimator
(``D_i`` in {0,1}, uniform marginals on ``R = 3`` values, weights in
{(2/(R+1), 2R/(R+1)) [coincidence], (2, 0) [no coincidence], (1, 1) [not shared]}), computing
``max_m hat H(m)`` is NP-hard, already with at most ``d = 2`` shared slots per episode:
``maxcut_estimator_instance`` builds records whose estimate equals ``const + kappa * cut(m)``.

Problem 3 (population risk of realizable adaptive policies).  ``maxcut_world`` builds a pair of policies
(decision DAGs of polynomial size, a common prefix variable selecting a gadget, binary uniform fields)
with ``a_m = const + cut(m) / (16 |E|)`` for every chronological mask ``m``.  Hence deciding
``R_het >= theta`` is NP-hard for explicitly given adaptive policies.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np

from .worlds import World, fixed_order, uniform_pmf

Edge = tuple[int, int]


def cut_value(edges: list[Edge], m: tuple[int, ...]) -> int:
    return sum(1 for a, b in edges if m[a] != m[b])


# ------------------------------------------------------------------------------------------ Problem 2
def maxcut_estimator_instance(n_vertices: int, edges: list[Edge], R: int = 3
                              ) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, float]:
    """Return ``(c, W0, W1, const, kappa)`` with ``sum_i c_i prod_t w_it(m_t) = const + kappa cut(m)``.

    Per edge (a, b): two episodes with D = 1, one coincident at a and non-coincident at b, the other the
    reverse.  Per vertex v: ``k_v = 2 deg(v) / (R - 1)`` coincident single-slot episodes (integer for R = 3).
    """
    if (2 % (R - 1)) != 0:
        raise ValueError("choose R with 2/(R-1) integer (R = 2 or 3)")
    q = n_vertices
    cw = (Fraction(2, R + 1), Fraction(2 * R, R + 1))     # (w(0), w(1)) on a coincidence
    nw = (Fraction(2), Fraction(0))                         # (w(0), w(1)) without coincidence
    rows0, rows1 = [], []

    def episode(spec: dict[int, tuple[Fraction, Fraction]]) -> None:
        r0 = [1.0] * q
        r1 = [1.0] * q
        for t, (w0, w1) in spec.items():
            r0[t], r1[t] = float(w0), float(w1)
        rows0.append(r0)
        rows1.append(r1)

    deg = [0] * q
    for a, b in edges:
        episode({a: cw, b: nw})
        episode({a: nw, b: cw})
        deg[a] += 1
        deg[b] += 1
    for v in range(q):
        for _ in range(2 * deg[v] // (R - 1)):
            episode({v: cw})
    n = len(rows0)
    c = np.full(n, 1.0 / n)
    # value: (1/n)[ sum_edges 2c0 (2 - m_a - m_b + (R-1) cut_e) + sum_v k_v c0 (1 + (R-1) m_v) ],  c0 = 2/(R+1)
    c0 = 2.0 / (R + 1)
    const = (sum(2 * c0 * 2 for _ in edges) + sum((2 * deg[v] // (R - 1)) * c0 for v in range(q))) / n
    kappa = 2 * c0 * (R - 1) / n
    return c, np.array(rows0), np.array(rows1), const, kappa


# ------------------------------------------------------------------------------------------ Problem 3
def maxcut_world(n_vertices: int, edges: list[Edge]) -> tuple[World, Fraction, Fraction]:
    """World with ``a_m = const + kappa * cut(m)``; returns ``(world, const, kappa)``.

    Common prefix ``U`` selects a gadget.  Edge gadget e = (a, b) (probability ``w = 1/(2|E|)``):
    A reads coordinates 0, 1 and pays ``X_0 xor X_1``; B makes its slot-a revelation at coordinate 0, its
    slot-b revelation at coordinate 1 and every other slot at a private dummy coordinate, and pays
    ``Y_0 xor Y_1``; harm ``= 1{C_B > C_A}`` has ``a = (1 - m_a m_b) / 4``.  Vertex gadget v (probability
    ``w deg(v) / 2``): A pays ``X_0``, B reads coordinate 0 at slot v and pays ``1 - Y_0``; ``a = (1 + m_v)/4``.
    """
    q = n_vertices
    E = len(edges)
    deg = [0] * q
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    w = Fraction(1, 2 * E)
    gadgets: list[tuple[str, tuple[int, ...]]] = [("edge", e) for e in edges] + \
        [("vertex", (v,)) for v in range(q) if deg[v] > 0]
    probs = [w for _ in edges] + [w * deg[v] / 2 for v in range(q) if deg[v] > 0]
    assert sum(probs) == 1
    dummies = list(range(2, 2 + q))          # private coordinates for the other slots

    def b_order(u: int) -> list[int]:
        kind, ends = gadgets[u]
        order = []
        for t in range(q):
            if kind == "edge" and t == ends[0]:
                order.append(0)
            elif kind == "edge" and t == ends[1]:
                order.append(1)
            elif kind == "vertex" and t == ends[0]:
                order.append(0)
            else:
                order.append(dummies[t])
        return order

    def a_order(u: int) -> list[int]:
        return [0, 1] if gadgets[u][0] == "edge" else [0]

    def a_cost(u: int, v: dict[int, int]) -> int:
        return v[0] ^ v[1] if gadgets[u][0] == "edge" else v[0]

    def b_cost(u: int, v: dict[int, int]) -> int:
        return v[0] ^ v[1] if gadgets[u][0] == "edge" else 1 - v[0]

    A = fixed_order(a_order, a_cost)
    B = fixed_order(b_order, b_cost)
    world = World([uniform_pmf(2)] * (2 + q), {u: p for u, p in enumerate(probs)}, A, B, q=q,
                  name=f"maxcut-{n_vertices}-{E}")
    # edge: w(1 - m_a m_b)/4 = w/4 - (w/8)(m_a + m_b) + (w/8) cut_e ; vertex: (w deg/2)(1 + m_v)/4.
    # Linear terms cancel; constant = wE/4 + wE/4 = 1/4; cut coefficient w/8 = 1/(16E).
    return world, Fraction(1, 4), w / 8
