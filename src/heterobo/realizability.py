"""Identification of R_het under realizability (Phase 2 of the GO/NO-GO table).

Marginal laws are mask-invariant (Proposition 7.1), so everything here is computed from objects that an
independent-worlds experiment can estimate: the conditional laws ``F_A|U``, ``F_B|U`` and the law of two
independent copies of ``C_A`` (or ``C_B``) given ``U``.  Bounds (docs/IDENTIFICATION_PHASE2.md):

* swap identity:   a_m + a_{m̄} = P(B > A ∧ A' + δ) + P(B > A ∨ A' + δ)             (exact, any mask)
* swap bounds:     a_m + a_{m̄} ∈ [Mk_lo(F_∧, F_B) + Mk_lo(F_∨, F_B), Mk_up(F_∧, F_B) + Mk_up(F_∨, F_B)]
* reverse crossing: a_m >= p_0 - (1 - max(τ_A, τ_B)) / 2   (τ = collision probability)
* spectral (spatial model): |H(ρ) - p_0| <= β = Σ_v sqrt(p_v(1-p_v) r_v(1-r_v))
All conditional on ``U = u``; average over ``u`` afterwards.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from fractions import Fraction
import math

from .masks import Mask, all_masks
from .worlds import History, World, runs_of_B

Law = dict[Fraction, Fraction]


# ------------------------------------------------------------------------------------------ laws
def conditional_marginals(world: World, u: int) -> tuple[Law, Law, Fraction]:
    """``(F_A|u, F_B|u, p0(u))``; ``F_B`` is computed at full refresh (it is mask-invariant)."""
    fa: Law = {}
    fb: Law = {}
    p0 = Fraction(0)
    for pa, xk, ha in world.runs_of_A(u):
        ca = Fraction(world.A.cost(u, ha))
        fa[ca] = fa.get(ca, Fraction(0)) + pa
    for pb, hb, _ in runs_of_B(world, u, {}, lambda s, j: 0):
        cb = Fraction(world.B.cost(u, hb))
        fb[cb] = fb.get(cb, Fraction(0)) + pb
    for a, pa in fa.items():
        for b, pb in fb.items():
            if b - a > world.delta:
                p0 += pa * pb
    return fa, fb, p0


def mask_risk_given_u(world: World, mask: Mask, u: int) -> Fraction:
    tot = Fraction(0)
    for pa, xk, ha in world.runs_of_A(u):
        ca = world.A.cost(u, ha)
        for pb, hb, _ in runs_of_B(world, u, xk, lambda s, j: mask[s] if s < len(mask) else world.tail_keep):
            tot += pa * pb * world.harm(ca, world.B.cost(u, hb))
    return tot


def min_max_laws(f: Mapping[Fraction, Fraction]) -> tuple[Law, Law]:
    """Laws of ``min(A, A')`` and ``max(A, A')`` for i.i.d. ``A, A' ~ f``."""
    lo: Law = {}
    hi: Law = {}
    for a, pa in f.items():
        for b, pb in f.items():
            lo[min(a, b)] = lo.get(min(a, b), Fraction(0)) + pa * pb
            hi[max(a, b)] = hi.get(max(a, b), Fraction(0)) + pa * pb
    return lo, hi


def collision(f: Mapping[Fraction, Fraction]) -> Fraction:
    return sum((p * p for p in f.values()), Fraction(0))


# ------------------------------------------------------------------------------------------ Makarov
def _cdf_le(f: Mapping[Fraction, Fraction], x: Fraction) -> Fraction:
    return sum((p for v, p in f.items() if v <= x), Fraction(0))


def _cdf_lt(f: Mapping[Fraction, Fraction], x: Fraction) -> Fraction:
    return sum((p for v, p in f.items() if v < x), Fraction(0))


def makarov_upper(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> Fraction:
    """``sup`` over couplings of ``P(B - A > delta)`` (finite supports): ``1 - max(0, sup_w F_B(w) - F_A((w-δ)^-))``."""
    best = Fraction(0)
    for w in fb:
        best = max(best, _cdf_le(fb, w) - _cdf_lt(fa, w - delta))
    return 1 - best


def makarov_lower(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> Fraction:
    """``inf`` over couplings of ``P(B - A > delta)``: ``max(0, sup_w P(B > w) + P(A < w - δ) - 1)``.

    The supremum over real ``w`` is attained at an atom ``c`` of ``B`` or of ``A + δ``, possibly as a one-sided
    limit; we evaluate the three candidates ``c - 0``, ``c``, ``c + 0`` exactly.
    """
    cands = set(fb) | {a + delta for a in fa}
    best = Fraction(0)
    for c in cands:
        gb_left = 1 - _cdf_lt(fb, c)            # P(B >= c) = lim_{w↑c} P(B > w)
        gb = 1 - _cdf_le(fb, c)                 # P(B > c)
        fa_left = _cdf_lt(fa, c - delta)        # lim_{w↑c} P(A < w - δ) = P(A < c - δ)
        fa_right = _cdf_le(fa, c - delta)       # lim_{w↓c} P(A < w - δ) = P(A <= c - δ)
        best = max(best, gb_left + fa_left - 1, gb + fa_left - 1, gb + fa_right - 1)
    return best


def makarov_lower_lp(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction) -> float:
    from scipy.optimize import linprog

    A, B = sorted(fa), sorted(fb)
    c = [(1.0 if b - a > delta else 0.0) for a in A for b in B]
    Aeq, beq = [], []
    for i in range(len(A)):
        Aeq.append([1.0 if ii == i else 0.0 for ii in range(len(A)) for _ in B])
        beq.append(float(fa[A[i]]))
    for j in range(len(B)):
        Aeq.append([1.0 if jj == j else 0.0 for _ in A for jj in range(len(B))])
        beq.append(float(fb[B[j]]))
    return float(linprog(c, A_eq=Aeq, b_eq=beq, bounds=(0, None), method="highs").fun)


# ------------------------------------------------------------------------------------------ bounds
def swap_bounds(fa: Law, fb: Law, delta: Fraction) -> tuple[Fraction, Fraction]:
    lo, hi = min_max_laws(fa)
    return (makarov_lower(lo, fb, delta) + makarov_lower(hi, fb, delta),
            makarov_upper(lo, fb, delta) + makarov_upper(hi, fb, delta))


def reverse_crossing_lower(fa: Law, fb: Law, p0: Fraction) -> Fraction:
    return max(Fraction(0), p0 - (1 - max(collision(fa), collision(fb))) / 2)


def spectral_beta(fa: Law, fb: Law, delta: Fraction) -> float:
    """``β = Σ_v sqrt(p_v (1 - p_v) r_v (1 - r_v))`` with ``p_v = P(A = v)``, ``r_v = P(B > v + δ)``."""
    total = 0.0
    for v, pv in fa.items():
        rv = sum((p for b, p in fb.items() if b > v + delta), Fraction(0))
        total += math.sqrt(float(pv * (1 - pv) * rv * (1 - rv)))
    return total


# ------------------------------------------------------------------------------------------ joint (swap)
def swap_joint(world: World, mask: Mask, u: int) -> Iterator[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Joint law of ``(C_A(X), C_A(Z), C_B)`` with B under ``mask`` (reference X, fresh Z): yields
    ``(prob, cost_A_on_X, cost_A_on_Z, cost_B)``.  Used to verify the swap identity exactly."""
    q = world.q
    for p1, xk, h1 in world.runs_of_A(u):
        c1 = Fraction(world.A.cost(u, h1))
        for p2, zk, h2 in world.runs_of_A(u):        # A on Z: an independent copy of the A-run
            c2 = Fraction(world.A.cost(u, h2))

            def rec(hist: History, nslots: int, xs: dict[int, int], zs: dict[int, int], prob: Fraction
                    ) -> Iterator[tuple[Fraction, Fraction]]:
                j = world.B.next_query(u, hist)
                if j is None:
                    yield prob, Fraction(world.B.cost(u, hist))
                    return
                seen = dict(hist)
                if j in seen:
                    yield from rec(hist + ((j, seen[j]),), nslots, xs, zs, prob)
                    return
                keep = mask[nslots] if nslots < q else world.tail_keep
                field = xs if keep else zs
                if j in field:
                    yield from rec(hist + ((j, field[j]),), nslots + 1, xs, zs, prob)
                else:
                    for v, pv in world.pmfs[j].items():
                        if pv:
                            nxs = {**xs, j: v} if keep else xs
                            nzs = zs if keep else {**zs, j: v}
                            yield from rec(hist + ((j, v),), nslots + 1, nxs, nzs, prob * pv)

            for pb, cb in rec((), 0, dict(xk), dict(zk), Fraction(1)):
                yield p1 * p2 * pb, c1, c2, cb


# ------------------------------------------------------------------------------------------ LP
def lp_upper_bound(q: int, b: Sequence[Fraction], lo: float, hi: float, pair_lo: float, pair_hi: float) -> float:
    """Sharp ``max_m a_m`` over the relaxation: stratum means ``b``, ``a_m in [lo, hi]`` for ``m != 0``,
    ``a_0 = b_0``, and ``a_m + a_{m̄} in [pair_lo, pair_hi]`` (one u-stratum).  Solved by LP for each
    candidate maximizing mask weight (symmetry: masks of equal weight are interchangeable)."""
    from scipy.optimize import linprog

    masks = all_masks(q)
    idx = {m: i for i, m in enumerate(masks)}
    best = 0.0
    for k in range(q + 1):
        target = next(m for m in masks if sum(m) == k)
        c = [0.0] * len(masks)
        c[idx[target]] = -1.0
        Aeq, beq, Aub, bub = [], [], [], []
        for kk in range(q + 1):
            row = [1.0 if sum(m) == kk else 0.0 for m in masks]
            Aeq.append(row)
            beq.append(float(b[kk]) * math.comb(q, kk))
        bounds = []
        for m in masks:
            bounds.append((float(b[0]), float(b[0])) if sum(m) == 0 else (lo, hi))
        for m in masks:
            mb = tuple(1 - x for x in m)
            if m < mb:
                row = [0.0] * len(masks)
                row[idx[m]] = row[idx[mb]] = 1.0
                Aub.append(row)
                bub.append(pair_hi)
                Aub.append([-x for x in row])
                bub.append(-pair_lo)
        res = linprog(c, A_ub=Aub or None, b_ub=bub or None, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
        if res.status == 0:
            best = max(best, -res.fun)
    return best


def lp_upper_bound_mixture(q: int, b: Sequence[Fraction], strata: Sequence[dict[str, float]],
                           weights: Sequence[float]) -> float:
    """Sharp max_m sum_u w_u a_m(u) over the relaxation with per-u constraints.

    ``strata[u]`` has keys ``p0, lo, hi, pair_lo, pair_hi``; ``a_0(u) = p0``; ``a_m(u) in [lo, hi]``;
    ``a_m(u) + a_{m̄}(u) in [pair_lo, pair_hi]``; ``sum_u w_u sum_{|m|=k} a_m(u) = binom(q,k) b_k``.
    By slot-permutation symmetry it suffices to try one maximizing mask per weight class.
    """
    from scipy.optimize import linprog

    masks = all_masks(q)
    nm, nu = len(masks), len(strata)
    idx = {m: i for i, m in enumerate(masks)}

    def var(u: int, m: Mask) -> int:
        return u * nm + idx[m]

    best = 0.0
    for k in range(q + 1):
        target = next(m for m in masks if sum(m) == k)
        c = [0.0] * (nm * nu)
        for u in range(nu):
            c[var(u, target)] = -weights[u]
        Aeq, beq, Aub, bub = [], [], [], []
        for kk in range(q + 1):
            row = [0.0] * (nm * nu)
            for u in range(nu):
                for m in masks:
                    if sum(m) == kk:
                        row[var(u, m)] = weights[u]
            Aeq.append(row)
            beq.append(float(b[kk]) * math.comb(q, kk))
        bounds = []
        for u in range(nu):
            s = strata[u]
            for m in masks:
                bounds.append((s["p0"], s["p0"]) if sum(m) == 0 else (s["lo"], s["hi"]))
        for u in range(nu):
            s = strata[u]
            for m in masks:
                mb = tuple(1 - x for x in m)
                if m < mb:
                    row = [0.0] * (nm * nu)
                    row[var(u, m)] = row[var(u, mb)] = 1.0
                    Aub.append(row)
                    bub.append(s["pair_hi"])
                    Aub.append([-x for x in row])
                    bub.append(-s["pair_lo"])
        res = linprog(c, A_ub=Aub or None, b_ub=bub or None, A_eq=Aeq, b_eq=beq,
                      bounds=[tuple(map(float, bd)) for bd in bounds], method="highs")
        if res.status == 0:
            best = max(best, -res.fun)
    return best


def identification_summary(world: World, risks: Mapping[Mask, Fraction]) -> dict[str, float]:
    """All bounds for one world (exact inputs, float outputs)."""
    from .coupling import certified_max
    from .masks import diagonal_coefficients
    from .partial_bounds import crossing_bound, stratum_bounds

    b = diagonal_coefficients(risks)
    strata, wts = [], []
    mk = cr = sw = 0.0
    p0_tot = Fraction(0)
    for u, pu in world.u_pmf.items():
        fa, fb, p0 = conditional_marginals(world, u)
        up, lo = makarov_upper(fa, fb, world.delta), makarov_lower(fa, fb, world.delta)
        rev = reverse_crossing_lower(fa, fb, p0)
        plo, phi = swap_bounds(fa, fb, world.delta)
        hi = min(float(up), crossing_bound(p0))
        lo_f = float(max(lo, rev))
        strata.append(dict(p0=float(p0), lo=lo_f, hi=hi, pair_lo=float(plo), pair_hi=float(phi)))
        wts.append(float(pu))
        mk += float(pu) * float(up)
        cr += float(pu) * crossing_bound(p0)
        sw += float(pu) * min(hi, float(phi) - lo_f)
        p0_tot += pu * p0
    s_lo, s_hi = stratum_bounds(b)
    return dict(R_het=float(max(risks.values())), R_hom=float(certified_max(b)[1]),
                prop4=float(s_hi), crossing=cr, crossing_uncond=crossing_bound(p0_tot), makarov=mk,
                swap_single=sw, lp=lp_upper_bound_mixture(world.q, b, strata, wts))


# ------------------------------------------------------------------------------------------ sharpness
def extremal_coupling(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction,
                      maximize: bool = True) -> dict[tuple[Fraction, Fraction], Fraction]:
    """Exact rational coupling attaining ``sup`` (or ``inf``) of ``P(B - A > delta)``.

    Threshold structure: ``b`` is compatible with every ``a < b - delta``.  Maximizing: match B atoms in
    increasing order to the smallest remaining A atoms below ``b - delta`` (greedy is optimal for nested
    compatibility sets); minimizing: same greedy on the complement relation ``b <= a + delta``.  Remaining mass
    is paired arbitrarily.  Validated against ``makarov_upper``/``makarov_lower``.
    """
    ra = {k: Fraction(v) for k, v in sorted(fa.items())}
    rb = {k: Fraction(v) for k, v in sorted(fb.items())}
    pi: dict[tuple[Fraction, Fraction], Fraction] = {}

    def add(a: Fraction, b: Fraction, m: Fraction) -> None:
        if m:
            pi[(a, b)] = pi.get((a, b), Fraction(0)) + m
            ra[a] -= m
            rb[b] -= m

    if maximize:
        for b in sorted(rb):
            for a in sorted(ra):
                if a < b - delta and rb[b] and ra[a]:
                    add(a, b, min(ra[a], rb[b]))
    else:   # maximize the number of non-harm pairs b <= a + delta: B ascending to smallest a >= b - delta
        for b in sorted(rb):
            for a in sorted(ra):
                if b <= a + delta and rb[b] and ra[a]:
                    add(a, b, min(ra[a], rb[b]))
    for a in sorted(ra):
        for b in sorted(rb):
            if ra[a] and rb[b]:
                add(a, b, min(ra[a], rb[b]))
    return pi


def makarov_extremal_world(fa: Mapping[Fraction, Fraction], fb: Mapping[Fraction, Fraction], delta: Fraction,
                           maximize: bool = True) -> World:
    """A realizable world (q = 1, no prefix) whose all-keep mask attains the Makarov bound exactly.

    One shared coordinate ``X_0`` uniform on ``{0..K-1}`` (``K`` = common denominator of the coupling masses),
    partitioned into blocks of size ``K * pi(a, b)``; A reads ``X_0`` and pays ``a`` on its block; B reads
    ``X_0`` at slot 0 and pays ``b``.  Marginals are exactly ``fa`` and ``fb``; with the mask kept,
    ``a_1 = Makarov``; with it refreshed, ``a_0 = p_0``.
    """
    from math import lcm

    from .worlds import fixed_order, uniform_pmf

    pi = extremal_coupling(fa, fb, delta, maximize)
    K = lcm(*[p.denominator for p in pi.values()])
    blocks: list[tuple[Fraction, Fraction]] = []
    for (a, b), p in sorted(pi.items()):
        blocks += [(a, b)] * int(p * K)
    A = fixed_order(lambda u: [0], lambda u, v: blocks[v[0]][0])
    B = fixed_order(lambda u: [0], lambda u, v: blocks[v[0]][1])
    return World([uniform_pmf(K)], {0: Fraction(1)}, A, B, q=1, delta=Fraction(delta),
                 name="makarov-extremal")


def asymmetry_bound(r: Fraction) -> Fraction:
    """q = 2, binary costs (harm iff B = 1 and A = 0): |a_10 - a_01| <= r (1 - r), r = P(B = 1 | u).

    Multi-mask realizability constraint not implied by any single-coupling (Makarov) bound; sharp
    (docs/IDENTIFICATION_PHASE2.md, Proposition I.5; Lean ``asymmetry_core``).
    """
    return r * (1 - r)
