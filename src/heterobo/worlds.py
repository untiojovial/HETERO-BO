"""Exact finite worlds: adaptive policies on a finite product space, enumerated in rational arithmetic.

Model (Section 3.1 of the research prompt, chronological version).

* Catalogue ``{0, ..., N-1}``; coordinate ``j`` has a finite law ``P_j`` (a dict value -> Fraction).
* ``X`` (reference field) and ``Z`` (fresh field) are independent, each with independent coordinates of
  law ``P_j``.
* ``U`` is the common information (prefix configurations, prefix observations, shared seeds), with a
  finite law, independent of ``X`` and ``Z``.  Prefix coordinates are not part of the catalogue here:
  whatever both runs share is encoded in ``U``.
* ``A`` runs on ``X``.  ``B`` runs on ``Y``: its ``t``-th *first* revelation, at configuration ``J_t``,
  returns ``X_{J_t}`` if ``mask[t] = 1`` and ``Z_{J_t}`` otherwise.  A revisited configuration returns
  its first realization and consumes no slot.
* ``D = 1{C_B - C_A > delta}``.

Policies are deterministic given ``U`` (seeds belong to ``U``).  The engine enumerates lazily: it only
branches on the coordinates that are actually read, so trees on large catalogues remain tractable.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from typing import Protocol, Union

from .masks import Mask, all_masks

History = tuple[tuple[int, int], ...]
Pmf = Mapping[int, Fraction]
Cost = Union[Fraction, int]


class Policy(Protocol):
    """A deterministic adaptive policy given the common information ``u``."""

    def next_query(self, u: int, history: History) -> int | None:
        """Next configuration to query, or ``None`` to stop."""

    def cost(self, u: int, history: History) -> Cost:
        """Final cost, as a function of the full history."""


# --------------------------------------------------------------------------------------------- trees
@dataclass(frozen=True)
class Leaf:
    cost: Cost


@dataclass(frozen=True)
class Read:
    coord: int
    children: Mapping[int, "Node"]


Node = Union[Leaf, Read]


@dataclass(frozen=True)
class TreePolicy:
    """Adaptive decision tree, one per value of ``u`` (``trees[u]``)."""

    trees: Mapping[int, Node]

    def _walk(self, u: int, history: History) -> Node:
        node = self.trees[u]
        for j, v in history:
            if not isinstance(node, Read) or node.coord != j:
                raise ValueError("history inconsistent with tree")
            node = node.children[v]
        return node

    def next_query(self, u: int, history: History) -> int | None:
        node = self._walk(u, history)
        return node.coord if isinstance(node, Read) else None

    def cost(self, u: int, history: History) -> Cost:
        node = self._walk(u, history)
        if not isinstance(node, Leaf):
            raise ValueError("history does not end at a leaf")
        return node.cost


@dataclass(frozen=True)
class FunctionPolicy:
    """Policy from two callables (used for fixed-order designs and GP-based policies)."""

    next_fn: Callable[[int, History], int | None]
    cost_fn: Callable[[int, History], Cost]

    def next_query(self, u: int, history: History) -> int | None:
        return self.next_fn(u, history)

    def cost(self, u: int, history: History) -> Cost:
        return self.cost_fn(u, history)


def fixed_order(coords_of_u: Callable[[int], Sequence[int]],
                cost_of_values: Callable[[int, dict[int, int]], Cost]) -> FunctionPolicy:
    """Non-adaptive design: read ``coords_of_u(u)`` in order; cost from the observed values."""

    def nxt(u: int, h: History) -> int | None:
        order = coords_of_u(u)
        return order[len(h)] if len(h) < len(order) else None

    def cst(u: int, h: History) -> Cost:
        return cost_of_values(u, dict(h))

    return FunctionPolicy(nxt, cst)


# --------------------------------------------------------------------------------------------- world
@dataclass
class World:
    """A finite comparison problem between a reference policy ``A`` and a candidate ``B``.

    ``q`` is the number of influential revelations of ``B``: masks have length ``q``; revelations after
    the ``q``-th are answered by ``tail_keep`` (the cost must not depend on them; see ``check_q``).
    The shared set ``S_A`` of Section 8 is chosen by ``shared_rule``:

    * ``"all"`` (default): every configuration ``A`` read;
    * ``"all_but_last"``: every read except ``A``'s last one; valid only when ``C_A`` does not depend on the
      value observed at the last read (e.g. the simple-regret cost);
    * ``"custom"``: ``a_influential(u, history_A)``.  **Validity requires a stopping set**: membership in
      ``S_A`` and ``C_A`` must be determined by the values at the coordinates of ``S_A`` (as read by a decision
      tree that only reads ``S_A``).  A value-dependent "influence" rule such as "flipping ``X_j`` changes
      ``C_A`` on this path" is NOT a stopping set and makes the change of measure biased in either direction
      (audits/POPPER_report.md, finding A; ``tests/test_importance.py::test_non_stopping_shared_set_fails``).
    """

    pmfs: Sequence[Pmf]
    u_pmf: Pmf
    A: Policy
    B: Policy
    q: int
    delta: Fraction = Fraction(0)
    tail_keep: int = 0
    a_influential: Callable[[int, History], frozenset[int]] | None = None
    shared_rule: str = "all"
    name: str = ""
    meta: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for p in list(self.pmfs) + [self.u_pmf]:
            if sum(p.values()) != 1 or any(v < 0 for v in p.values()):
                raise ValueError("every pmf must be a probability vector in exact arithmetic")

    @property
    def N(self) -> int:
        return len(self.pmfs)

    def harm(self, cost_a: Cost, cost_b: Cost) -> int:
        return int(Fraction(cost_b) - Fraction(cost_a) > self.delta)

    def shared_set(self, u: int, hist_a: History) -> frozenset[int]:
        if self.shared_rule == "all":
            return frozenset(j for j, _ in hist_a)
        if self.shared_rule == "all_but_last":
            return frozenset(j for j, _ in hist_a[:-1])
        if self.shared_rule == "custom" and self.a_influential is not None:
            return self.a_influential(u, hist_a)
        raise ValueError("shared_rule must be 'all', 'all_but_last' or 'custom' (with a_influential)")

    # ------------------------------------------------------------------------- enumeration of A
    def runs_of_A(self, u: int) -> Iterator[tuple[Fraction, dict[int, int], History]]:
        """Yield ``(probability, known X values, history of A)`` over all executions of ``A``."""

        def rec(known: dict[int, int], hist: History, prob: Fraction
                ) -> Iterator[tuple[Fraction, dict[int, int], History]]:
            j = self.A.next_query(u, hist)
            if j is None:
                yield prob, known, hist
                return
            if j in known:                      # revisit: cached value
                yield from rec(known, hist + ((j, known[j]),), prob)
                return
            for v, p in self.pmfs[j].items():
                if p:
                    yield from rec({**known, j: v}, hist + ((j, v),), prob * p)

        yield from rec({}, (), Fraction(1))


def _keep_of(world: World, mask: Mask, slot: int) -> int:
    return mask[slot] if slot < len(mask) else world.tail_keep


def runs_of_B(world: World, u: int, x_known: dict[int, int], keep_of_slot: Callable[[int, int], int]
              ) -> Iterator[tuple[Fraction, History, list[int]]]:
    """Executions of ``B`` given the reference values known so far.

    ``keep_of_slot(slot, coord)`` decides keep (1) or refresh (0) for a first revelation; it receives
    both the chronological slot and the configuration, so that chronological, spatial and adaptive masks
    share one engine.  Unknown reference values are drawn lazily from ``P_j`` (they are independent of
    everything read so far).  Yields ``(probability, history of B, coordinates of B's slots)``.
    """

    def rec(xk: dict[int, int], hist: History, slots: list[int], prob: Fraction
            ) -> Iterator[tuple[Fraction, History, list[int]]]:
        j = world.B.next_query(u, hist)
        if j is None:
            yield prob, hist, slots
            return
        seen = dict(hist)
        if j in seen:                           # revisit: first realization
            yield from rec(xk, hist + ((j, seen[j]),), slots, prob)
            return
        slot = len(slots)
        if keep_of_slot(slot, j):
            if j in xk:
                yield from rec(xk, hist + ((j, xk[j]),), slots + [j], prob)
            else:
                for v, p in world.pmfs[j].items():
                    if p:
                        yield from rec({**xk, j: v}, hist + ((j, v),), slots + [j], prob * p)
        else:
            for v, p in world.pmfs[j].items():  # fresh Z_j, independent of everything
                if p:
                    yield from rec(xk, hist + ((j, v),), slots + [j], prob * p)

    yield from rec(dict(x_known), (), [], Fraction(1))


def harm_probability(world: World, keep_of_slot: Callable[[int, int], int]) -> Fraction:
    total = Fraction(0)
    for u, pu in world.u_pmf.items():
        for pa, xk, ha in world.runs_of_A(u):
            ca = world.A.cost(u, ha)
            for pb, hb, _ in runs_of_B(world, u, xk, keep_of_slot):
                total += pu * pa * pb * world.harm(ca, world.B.cost(u, hb))
    return total


def mask_risk(world: World, mask: Mask) -> Fraction:
    """``a_m = P(D = 1 | do(M = m))`` for a chronological mask (Theorem 1)."""
    if len(mask) != world.q:
        raise ValueError("mask length must equal q")
    return harm_probability(world, lambda s, j: _keep_of(world, mask, s))


def mask_risks(world: World) -> dict[Mask, Fraction]:
    return {m: mask_risk(world, m) for m in all_masks(world.q)}


def spatial_mask_risk(world: World, coord_mask: Sequence[int]) -> Fraction:
    """Harm when the keep decision is attached to the configuration (spatial model)."""
    return harm_probability(world, lambda s, j: coord_mask[j])


def spatial_mask_risks(world: World) -> dict[Mask, Fraction]:
    return {m: spatial_mask_risk(world, m) for m in all_masks(world.N)}


def check_q(world: World) -> bool:
    """True if revelations after the ``q``-th cannot change the harm (tail keep vs tail refresh)."""
    for m in all_masks(world.q):
        a0 = harm_probability(world, _tail_rule(m, 0))
        a1 = harm_probability(world, _tail_rule(m, 1))
        if a0 != a1:
            return False
    return True


def _tail_rule(m: Mask, tail: int) -> Callable[[int, int], int]:
    def rule(s: int, j: int) -> int:
        return m[s] if s < len(m) else tail
    return rule


# ---------------------------------------------------------------- independent check: full-field coupling
def refresh_curve_point_bruteforce(world: World, rho: Fraction) -> Fraction:
    """Per-coordinate refresh ``eta_j = X_j if V_j < rho else Z_j`` by brute force over (X, Z, V).

    Independent code path (does not use chronological slots): runs both policies on complete fields.
    Exponential in ``N``; for small validation worlds only.
    """
    N = world.N
    supports = [list(p.items()) for p in world.pmfs]
    total = Fraction(0)
    for u, pu in world.u_pmf.items():
        for xs in product(*supports):
            px = _prod(p for _, p in xs)
            x = [v for v, _ in xs]
            ca = world.A.cost(u, _run_full(world.A, u, x))
            for zs in product(*supports):
                pz = _prod(p for _, p in zs)
                z = [v for v, _ in zs]
                for keep in product((0, 1), repeat=N):
                    pk = _prod(rho if k else 1 - rho for k in keep)
                    eta = [xv if k else zv for xv, zv, k in zip(x, z, keep)]
                    cb = world.B.cost(u, _run_full(world.B, u, eta))
                    total += pu * px * pz * pk * world.harm(ca, cb)
    return total


def _run_full(policy: Policy, u: int, field_values: Sequence[int]) -> History:
    hist: History = ()
    while True:
        j = policy.next_query(u, hist)
        if j is None:
            return hist
        hist = hist + ((j, field_values[j]),)


def _prod(it: Iterable[Fraction]) -> Fraction:
    out = Fraction(1)
    for v in it:
        out *= v
    return out


def uniform_pmf(R: int) -> dict[int, Fraction]:
    return {v: Fraction(1, R) for v in range(R)}
