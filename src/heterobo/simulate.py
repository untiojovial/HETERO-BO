"""Monte Carlo episodes under the overlap proposal.

* ``path_table``: the exact law of episode records (enumerated from ``importance.proposal_paths``); sampling
  from it gives exact i.i.d. episodes for small validation worlds (coverage studies).
* ``simulate``: a live sampler for any ``World`` (draws reference, fresh and coin values on the fly),
  validated against ``path_table`` in the tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Mapping
from fractions import Fraction

import numpy as np

from .certificates import Records
from .importance import local_weights, proposal_paths
from .worlds import History, World


@dataclass
class PathTable:
    prob: np.ndarray       # (P,)
    D: np.ndarray          # (P,)
    W0: np.ndarray         # (P, q)
    W1: np.ndarray         # (P, q)
    lam: float

    def sample(self, n: int, rng: np.random.Generator) -> Records:
        idx = rng.choice(len(self.prob), size=n, p=self.prob)
        return Records(self.D[idx], self.W0[idx], self.W1[idx], self.lam)


def path_table(world: World, lam: Fraction = Fraction(1, 2)) -> PathTable:
    probs, Ds, W0s, W1s = [], [], [], []
    for p in proposal_paths(world, lam):
        w0 = np.ones(world.q)
        w1 = np.ones(world.q)
        for slot, a, b, _, _ in p.shared:
            w0[slot], w1[slot] = float(a), float(b)
        probs.append(float(p.prob))
        Ds.append(float(p.harm))
        W0s.append(w0)
        W1s.append(w1)
    pr = np.array(probs)
    return PathTable(pr / pr.sum(), np.array(Ds), np.array(W0s), np.array(W1s), float(lam))


def _draw(pmf: Mapping[int, Fraction], rng: np.random.Generator) -> int:
    vals = list(pmf)
    p = np.array([float(pmf[v]) for v in vals])
    return int(vals[rng.choice(len(vals), p=p / p.sum())])


def simulate(world: World, n: int, rng: np.random.Generator, lam: Fraction = Fraction(1, 2)) -> Records:
    """``n`` i.i.d. episodes under the overlap proposal, sampled live."""
    D = np.zeros(n)
    W0 = np.ones((n, world.q))
    W1 = np.ones((n, world.q))
    us = list(world.u_pmf)
    pu = np.array([float(world.u_pmf[u]) for u in us])
    for i in range(n):
        u = us[rng.choice(len(us), p=pu / pu.sum())]
        x: dict[int, int] = {}
        ha: History = ()
        while (j := world.A.next_query(u, ha)) is not None:
            if j not in x:
                x[j] = _draw(world.pmfs[j], rng)
            ha = ha + ((j, x[j]),)
        S = world.shared_set(u, ha)
        hb: History = ()
        slot = 0
        while (j := world.B.next_query(u, hb)) is not None:
            seen = dict(hb)
            if j in seen:
                hb = hb + ((j, seen[j]),)
                continue
            if slot < world.q and j in S:
                y = x[j] if rng.random() < float(lam) else _draw(world.pmfs[j], rng)
                w0, w1 = local_weights(world.pmfs[j], x[j], y, lam)
                W0[i, slot], W1[i, slot] = float(w0), float(w1)
            else:
                y = _draw(world.pmfs[j], rng)
            hb = hb + ((j, y),)
            slot += 1
        D[i] = world.harm(world.A.cost(u, ha), world.B.cost(u, hb))
    return Records(D, W0, W1, float(lam))
