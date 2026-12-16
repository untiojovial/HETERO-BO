"""Random adaptive decision-tree worlds for exact validation (Study A)."""

from __future__ import annotations

import random
from fractions import Fraction

from .worlds import Leaf, Node, Read, TreePolicy, World


def random_pmf(rng: random.Random, R: int, uniform: bool) -> dict[int, Fraction]:
    if uniform:
        return {v: Fraction(1, R) for v in range(R)}
    w = [rng.randint(1, 6) for _ in range(R)]
    s = sum(w)
    return {v: Fraction(x, s) for v, x in enumerate(w)}


def random_tree(rng: random.Random, N: int, R: int, depth: int, costs: list[int],
                pool: list[int] | None = None, p_stop: float = 0.0) -> Node:
    coords = list(range(N)) if pool is None else pool

    def build(unread: frozenset[int], level: int) -> Node:
        if level == depth or not unread or (level > 0 and rng.random() < p_stop):
            return Leaf(rng.choice(costs))
        j = rng.choice(sorted(unread))
        return Read(j, {v: build(unread - {j}, level + 1) for v in range(R)})

    return build(frozenset(coords), 0)


def random_world(seed: int, N: int = 4, R: int = 2, depth_a: int = 2, depth_b: int = 3, n_u: int = 1,
                 uniform: bool = True, overlap: str = "mixed", costs: tuple[int, ...] = (0, 1, 2),
                 delta: Fraction = Fraction(0)) -> World:
    """Random pair of adaptive trees.  ``overlap``: 'none' (disjoint pools), 'full' (same pool) or 'mixed'."""
    rng = random.Random(seed)
    pmfs = [random_pmf(rng, R, uniform) for _ in range(N)]
    if overlap == "none":
        half = N // 2
        pa, pb = list(range(half)), list(range(half, N))
    else:
        pa = pb = list(range(N))
    A = TreePolicy({u: random_tree(rng, N, R, depth_a, list(costs), pa) for u in range(n_u)})
    B = TreePolicy({u: random_tree(rng, N, R, depth_b, list(costs), pb, p_stop=0.15 if overlap == "mixed" else 0)
                    for u in range(n_u)})
    w = [rng.randint(1, 3) for _ in range(n_u)]
    u_pmf = {u: Fraction(x, sum(w)) for u, x in enumerate(w)}
    q = min(depth_b, len(pb))
    return World(pmfs, u_pmf, A, B, q=q, delta=delta, name=f"random-{seed}")
