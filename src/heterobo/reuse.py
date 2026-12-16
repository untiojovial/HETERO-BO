"""Phase 3: one reference sample, every predictable coupling.

Theorem 5 only needs the target kernel at each revelation to be ``delta_{X_J}`` or ``P_J`` (or a mixture) as a
*predictable* function of the past.  Hence the same overlap-proposal paths reweight to:

* chronological masks ``m`` (Theorem 5);
* spatial masks (keep decision attached to the configuration);
* adaptive masks ``nu(slot, J, history_B)`` (any predictable rule), the most general refresh mechanism.

``full_is=True`` builds the ablation proposal that mixes at *every* influential revelation (no elimination of
non-shared revelations); unread reference values are then drawn by the simulator.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction

from .importance import local_weights
from .worlds import History, World

Rule = Callable[[int, int, History], int]          # (slot, configuration, B history) -> keep (1) / refresh (0)


@dataclass(frozen=True)
class GPath:
    prob: Fraction
    harm: int
    steps: tuple[tuple[int, int, History, Fraction, Fraction], ...]   # (slot, J, history, w0, w1) at mixed slots


def general_paths(world: World, lam: Fraction = Fraction(1, 2), full_is: bool = False) -> Iterator[GPath]:
    if not 0 < lam < 1:
        raise ValueError("lambda must lie in (0, 1)")
    for u, pu in world.u_pmf.items():
        for pa, xk0, ha in world.runs_of_A(u):
            ca = world.A.cost(u, ha)
            S = world.shared_set(u, ha)

            def rec(hist: History, nslots: int, xk: dict[int, int], steps: tuple[tuple[int, int, History, Fraction, Fraction], ...],
                    prob: Fraction) -> Iterator[GPath]:
                j = world.B.next_query(u, hist)
                if j is None:
                    yield GPath(prob, world.harm(ca, world.B.cost(u, hist)), steps)
                    return
                seen = dict(hist)
                if j in seen:
                    yield from rec(hist + ((j, seen[j]),), nslots, xk, steps, prob)
                    return
                pmf = world.pmfs[j]
                mixed = nslots < world.q and (j in S or full_is)
                if mixed and j not in xk:          # full IS at a non-shared revelation: draw the unread X_j
                    for x, px in pmf.items():
                        if px:
                            yield from rec(hist, nslots, {**xk, j: x}, steps, prob * px)
                    return
                if mixed:
                    x = xk[j]
                    for y, py in pmf.items():
                        qy = lam * (1 if y == x else 0) + (1 - lam) * py
                        if qy:
                            w0, w1 = local_weights(pmf, x, y, lam)
                            yield from rec(hist + ((j, y),), nslots + 1, xk,
                                           steps + ((nslots, j, hist, w0, w1),), prob * qy)
                else:
                    for y, py in pmf.items():
                        if py:
                            yield from rec(hist + ((j, y),), nslots + 1, xk, steps, prob * py)

            for path in rec((), 0, dict(xk0), (), Fraction(1)):
                yield GPath(pu * pa * path.prob, path.harm, path.steps)


def rule_weight(path: GPath, rule: Rule) -> Fraction:
    w = Fraction(1)
    for slot, j, hist, w0, w1 in path.steps:
        w *= w1 if rule(slot, j, hist) else w0
    return w


def is_moments(world: World, rule: Rule, lam: Fraction = Fraction(1, 2), full_is: bool = False
               ) -> tuple[Fraction, Fraction, Fraction]:
    """``(E_Q[D W], E_Q[W], E_Q[W^2])`` for a predictable keep rule."""
    a = mw = s2 = Fraction(0)
    for p in general_paths(world, lam, full_is):
        w = rule_weight(p, rule)
        a += p.prob * p.harm * w
        mw += p.prob * w
        s2 += p.prob * w * w
    return a, mw, s2


def rule_risk(world: World, rule: Rule) -> Fraction:
    """Exact target harm when B's ``t``-th influential revelation keeps iff ``rule(t, J_t, history) == 1``."""
    total = Fraction(0)
    for u, pu in world.u_pmf.items():
        for pa, xk0, ha in world.runs_of_A(u):
            ca = world.A.cost(u, ha)

            def rec(hist: History, nslots: int, xk: dict[int, int], prob: Fraction) -> Iterator[tuple[Fraction, History]]:
                j = world.B.next_query(u, hist)
                if j is None:
                    yield prob, hist
                    return
                seen = dict(hist)
                if j in seen:
                    yield from rec(hist + ((j, seen[j]),), nslots, xk, prob)
                    return
                keep = rule(nslots, j, hist) if nslots < world.q else world.tail_keep
                if keep and j in xk:
                    yield from rec(hist + ((j, xk[j]),), nslots + 1, xk, prob)
                else:
                    for v, pv in world.pmfs[j].items():
                        if pv:
                            nx = {**xk, j: v} if keep else xk
                            yield from rec(hist + ((j, v),), nslots + 1, nx, prob * pv)

            for pb, hb in rec((), 0, dict(xk0), Fraction(1)):
                total += pu * pa * pb * world.harm(ca, world.B.cost(u, hb))
    return total
