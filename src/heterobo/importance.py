"""Overlap importance sampling: one reference trajectory reweighted to every mask (Sections 8-11).

Reference (proposal) law ``Q_lambda``.  ``A`` runs on ``X`` first.  At ``B``'s ``t``-th influential first
revelation, at configuration ``j = J_t``:

* if ``j`` is in the shared set ``S_A`` (configurations whose reference value can affect ``C_A``), the
  revealed value is drawn from ``lambda * delta_{X_j} + (1 - lambda) * P_j``;
* otherwise it is drawn from ``P_j`` (the target law does not depend on the mask there).

For a target mask ``m`` the local likelihood ratio at a shared slot with reference value ``x`` and
revealed value ``y`` is

    w(1; y) = 1{y = x} / (lambda + (1 - lambda) P_j(x))
    w(0; y) = P_j(y) / (lambda 1{y = x} + (1 - lambda) P_j(y))

and ``W_m`` is the product over shared slots (``1`` elsewhere).  With ``lambda = 1/2`` and uniform
``P_j`` on ``R`` values these are the weights of Section 8.3.  The functions below compute every
expectation of Theorems 5 and 6 exactly by enumeration.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction

from .masks import Mask, all_masks
from .worlds import History, Pmf, World


def local_weights(pmf: Pmf, x: int, y: int, lam: Fraction) -> tuple[Fraction, Fraction]:
    """``(w(0; y), w(1; y))`` at a shared slot with reference ``x`` and revealed value ``y``."""
    px, py = Fraction(pmf.get(x, 0)), Fraction(pmf.get(y, 0))
    q_y = lam * (1 if y == x else 0) + (1 - lam) * py
    if q_y == 0:
        raise ValueError("value outside the support of the proposal")
    w1 = Fraction(1 if y == x else 0) / (lam + (1 - lam) * px)
    w0 = py / q_y
    return w0, w1


def second_moment_factors(pmf: Pmf, x: int, lam: Fraction) -> tuple[Fraction, Fraction]:
    """``(V_0, V_1)``: conditional second moments of the two local weights under ``Q_lambda``.

    ``V_1 = 1 / p`` and ``V_0 = pi^2 / p + (1 - pi) / (1 - lambda)`` with ``pi = P(x)`` and
    ``p = lambda + (1 - lambda) pi`` (Section 9; derived in docs/MATH_PHASE1_2.md).
    """
    if not 0 < lam < 1:
        raise ValueError("lambda must lie in (0, 1)")
    pi = Fraction(pmf[x])
    p = lam + (1 - lam) * pi
    return pi**2 / p + (1 - pi) / (1 - lam), 1 / p


@dataclass(frozen=True)
class Path:
    """One execution under the proposal: probability, harm and the shared-slot weight pairs."""

    prob: Fraction
    harm: int
    shared: tuple[tuple[int, Fraction, Fraction, Fraction, Fraction], ...]
    # entries: (slot, w0, w1, V0, V1) for each shared influential slot, in chronological order


def proposal_paths(world: World, lam: Fraction = Fraction(1, 2)) -> Iterator[Path]:
    """Enumerate all executions under ``Q_lambda`` (exact)."""
    if not 0 < lam < 1:
        raise ValueError("lambda must lie in (0, 1)")
    for u, pu in world.u_pmf.items():
        for pa, xk, ha in world.runs_of_A(u):
            ca = world.A.cost(u, ha)
            S = world.shared_set(u, ha)

            def rec(hist: History, nslots: int, shared: tuple[tuple[int, Fraction, Fraction, Fraction, Fraction], ...],
                    prob: Fraction) -> Iterator[Path]:
                j = world.B.next_query(u, hist)
                if j is None:
                    yield Path(prob, world.harm(ca, world.B.cost(u, hist)), shared)
                    return
                seen = dict(hist)
                if j in seen:
                    yield from rec(hist + ((j, seen[j]),), nslots, shared, prob)
                    return
                pmf = world.pmfs[j]
                if nslots < world.q and j in S:
                    x = xk[j]
                    V0, V1 = second_moment_factors(pmf, x, lam)
                    for y, py in pmf.items():
                        qy = lam * (1 if y == x else 0) + (1 - lam) * py
                        if qy:
                            w0, w1 = local_weights(pmf, x, y, lam)
                            yield from rec(hist + ((j, y),), nslots + 1,
                                           shared + ((nslots, w0, w1, V0, V1),), prob * qy)
                else:
                    for y, py in pmf.items():
                        if py:
                            yield from rec(hist + ((j, y),), nslots + 1, shared, prob * py)

            for path in rec((), 0, (), Fraction(1)):
                yield Path(pu * pa * path.prob, path.harm, path.shared)


def weight(path: Path, mask: Mask, depth: int | None = None) -> Fraction:
    """``W_m`` (or ``W_m^{(d)}``: product over the first ``depth`` shared slots)."""
    w = Fraction(1)
    for i, (slot, w0, w1, _, _) in enumerate(path.shared):
        if depth is not None and i >= depth:
            break
        w *= w1 if mask[slot] else w0
    return w


def variance_normalizer(path: Path, mask: Mask) -> Fraction:
    """``prod`` over shared slots of ``V_{m_t}``: the predictable compensator of ``W_m^2``."""
    out = Fraction(1)
    for slot, _, _, V0, V1 in path.shared:
        out *= V1 if mask[slot] else V0
    return out


@dataclass(frozen=True)
class MaskMoments:
    a_is: Fraction           # E_Q[D W_m]                         (Theorem 5: equals a_m)
    mean_w: Fraction         # E_Q[W_m]                           (equals 1)
    second_w: Fraction       # E_Q[W_m^2]
    second_dw: Fraction      # E_Q[D W_m^2]                       (variance proxy of the estimator)
    martingale: Fraction     # E_Q[W_m^2 / prod V_{m_t}]          (equals 1)
    max_w: Fraction          # ess sup of W_m under Q
    max_overlap: int         # ess sup of M (shared influential slots)
    lower: Fraction | None   # L_m^{(d)} = E_Q[D W_m 1{M <= d}]   (Theorem 6)
    upper: Fraction | None   # U_m^{(d)} = L + E_Q[W_m^{(d)} 1{M > d}]
    second_trunc: Fraction | None  # E_Q[(W^{(d)}(D 1{M<=d} + 1{M>d}))^2]


def proposal_moments(world: World, lam: Fraction = Fraction(1, 2), depth: int | None = None
                     ) -> dict[Mask, MaskMoments]:
    paths = list(proposal_paths(world, lam))
    out: dict[Mask, MaskMoments] = {}
    for m in all_masks(world.q):
        a = mw = s2 = sdw = mart = Fraction(0)
        lo = up = s2t = Fraction(0)
        mx = Fraction(0)
        mo = 0
        for p in paths:
            w = weight(p, m)
            a += p.prob * p.harm * w
            mw += p.prob * w
            s2 += p.prob * w * w
            sdw += p.prob * p.harm * w * w
            mart += p.prob * w * w / variance_normalizer(p, m)
            mx = max(mx, w)
            mo = max(mo, len(p.shared))
            if depth is not None:
                M = len(p.shared)
                if M <= depth:
                    lo += p.prob * p.harm * w
                    s2t += p.prob * (p.harm * w) ** 2
                else:
                    wd = weight(p, m, depth)
                    up += p.prob * wd
                    s2t += p.prob * wd**2
        out[m] = MaskMoments(a, mw, s2, sdw, mart, mx, mo,
                             lo if depth is not None else None,
                             lo + up if depth is not None else None,
                             s2t if depth is not None else None)
    return out


def overlap_exceedance(world: World, mask: Mask, depth: int) -> Fraction:
    """``P_m(M > d)`` computed directly under the *target* mask (not under the proposal)."""
    from .worlds import runs_of_B  # local import to keep the module graph acyclic

    total = Fraction(0)
    for u, pu in world.u_pmf.items():
        for pa, xk, ha in world.runs_of_A(u):
            S = world.shared_set(u, ha)
            for pb, hb, slots in runs_of_B(world, u, xk,
                                           lambda s, j: mask[s] if s < len(mask) else world.tail_keep):
                M = sum(1 for s, j in enumerate(slots) if s < world.q and j in S)
                if M > depth:
                    total += pu * pa * pb
    return total


def overlap_distribution_target(world: World, mask: Mask) -> dict[int, Fraction]:
    """Law of the effective overlap ``M`` under the target mask."""
    from .worlds import runs_of_B

    dist: dict[int, Fraction] = {}
    for u, pu in world.u_pmf.items():
        for pa, xk, ha in world.runs_of_A(u):
            S = world.shared_set(u, ha)
            for pb, hb, slots in runs_of_B(world, u, xk,
                                           lambda s, j: mask[s] if s < len(mask) else world.tail_keep):
                M = sum(1 for s, j in enumerate(slots) if s < world.q and j in S)
                dist[M] = dist.get(M, Fraction(0)) + pu * pa * pb
    return dist


def coin_weight_second_moment(world: World, mask: Mask, lam: Fraction = Fraction(1, 2)) -> Fraction:
    """``E_Q[W'^2]`` for the *unmarginalized* weight that uses the latent keep coin.

    ``W' = prod_shared 1{coin_t = m_t} / P(coin_t = m_t)``.  ``W_m = E_Q[W' | values]`` (Rao-Blackwell),
    so ``E[W_m^2] <= E[W'^2]``.  Used by the ablation "with and without marginalization".
    """
    from .worlds import runs_of_B

    total = Fraction(0)
    for u, pu in world.u_pmf.items():
        for pa, xk, ha in world.runs_of_A(u):
            S = world.shared_set(u, ha)

            def rec(hist: History, nslots: int, w2: Fraction, prob: Fraction) -> Iterator[tuple[Fraction, Fraction]]:
                j = world.B.next_query(u, hist)
                if j is None:
                    yield prob, w2
                    return
                seen = dict(hist)
                if j in seen:
                    yield from rec(hist + ((j, seen[j]),), nslots, w2, prob)
                    return
                pmf = world.pmfs[j]
                if nslots < world.q and j in S:
                    for coin, pc in ((1, lam), (0, 1 - lam)):
                        f = (1 / pc) ** 2 if coin == mask[nslots] else Fraction(0)
                        if coin:
                            yield from rec(hist + ((j, xk[j]),), nslots + 1, w2 * f, prob * pc)
                        else:
                            for y, py in pmf.items():
                                if py:
                                    yield from rec(hist + ((j, y),), nslots + 1, w2 * f, prob * pc * py)
                else:
                    for y, py in pmf.items():
                        if py:
                            yield from rec(hist + ((j, y),), nslots + 1, w2, prob * py)

            for pr, w2 in rec((), 0, Fraction(1), Fraction(1)):
                total += pu * pa * pr * w2
    _ = runs_of_B
    return total


# ------------------------------------------------------------------ local (box) certification, Section 7.7
def rho_weight(path: Path, rho: tuple[Fraction, ...]) -> Fraction:
    """``W_rho = prod_shared [rho_t w(1) + (1 - rho_t) w(0)]``: likelihood ratio of the independent-coin target."""
    w = Fraction(1)
    for slot, w0, w1, _, _ in path.shared:
        w *= rho[slot] * w1 + (1 - rho[slot]) * w0
    return w


def local_variance_factor(pi: Fraction, r: Fraction, rho: Fraction) -> Fraction:
    """``E_Q[w(rho)^2 | x] = 1 + (rho - r)^2 kappa(pi, r)`` for the proposal ``Q_r = r delta_x + (1-r) P``."""
    kappa = (1 - pi) ** 2 / (r + (1 - r) * pi) + (1 - pi) / (1 - r)
    return 1 + (rho - r) ** 2 * kappa


def rho_moments(world: World, lam: Fraction, rho: tuple[Fraction, ...]) -> tuple[Fraction, Fraction, Fraction]:
    """``(E_Q[D W_rho], E_Q[W_rho^2], E_Q[W_rho^2 / prod_shared V(rho_t)])`` (exact)."""
    a = s2 = mart = Fraction(0)
    for p in proposal_paths(world, lam):
        w = rho_weight(p, rho)
        a += p.prob * p.harm * w
        s2 += p.prob * w * w
        norm = Fraction(1)
        for slot, w0, w1, V0, V1 in p.shared:
            # recover pi from V1 = 1/(lam + (1-lam) pi)
            pi = (1 / V1 - lam) / (1 - lam)
            norm *= local_variance_factor(pi, lam, rho[slot])
        mart += p.prob * w * w / norm
    return a, s2, mart
