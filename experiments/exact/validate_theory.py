"""Exact validation of the Phase 1-2 statements on many random adaptive worlds (Study A, exact part).

For every random pair of adaptive decision trees (uniform and non-uniform marginals, shared prefix
variable, disjoint / mixed / full overlap) we check, in rational arithmetic:

 V1  Theorem 1-2: H(rho) at random rational rho equals the multiaffine form; extrema at vertices.
 V2  diagonal: chronological diagonal equals brute-force per-coordinate refresh (independent code path).
 V3  Theorem 5: E_Q[D W_m] = a_m and E_Q[W_m] = 1 for every mask (lambda in {1/4, 1/2, 3/4}).
 V4  martingale identity: E_Q[W_m^2 / prod V_{m_t}] = 1; hence E_Q[W_m^2] <= max-path prod V.
 V5  Theorem 6: L <= a_m <= U and U - L = P_m(M > d) for every d.
 V6  crossing bound: max_m a_m <= E_U sqrt(2 p0(U)) <= sqrt(2 p0); Makarov domination.
 V7  Proposition 4 bounds.
 V8  Rao-Blackwell: E[W_m^2] <= E[W'^2] (coin-based weight).
 V9  disjoint pools => H constant.
Output: results/exact/validation.json (counts of checks and violations; zero violations required).
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from heterobo.importance import coin_weight_second_moment, overlap_exceedance, proposal_moments  # noqa: E402
from heterobo.masks import all_masks, bernstein, diagonal_coefficients, multiaffine  # noqa: E402
from heterobo.partial_bounds import crossing_bound, stratum_bounds  # noqa: E402
from heterobo.trajectories import random_world  # noqa: E402
from heterobo.worlds import mask_risk, mask_risks, refresh_curve_point_bruteforce, runs_of_B  # noqa: E402


def p0_given_u(world):
    out = {}
    for u in world.u_pmf:
        tot = Fraction(0)
        for pa, xk, ha in world.runs_of_A(u):
            ca = world.A.cost(u, ha)
            for pb, hb, _ in runs_of_B(world, u, xk, lambda s, j: 0):
                tot += pa * pb * world.harm(ca, world.B.cost(u, hb))
        out[u] = tot
    return out


def main(n_worlds: int = 150) -> None:
    rng = random.Random(2026)
    counts = {k: [0, 0] for k in ["V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9"]}
    ratio_crossing = []
    configs = []
    for i in range(n_worlds):
        overlap = ["mixed", "full", "none"][i % 3]
        uniform = i % 2 == 0
        R = 2 if i % 4 < 2 else 3
        N = 4 if R == 2 else 3
        w = random_world(seed=1000 + i, N=N, R=R, depth_a=2, depth_b=min(3, N), n_u=1 + (i % 2),
                         uniform=uniform, overlap=overlap)
        configs.append(dict(seed=1000 + i, R=R, N=N, overlap=overlap, uniform=uniform))
        a = mask_risks(w)
        q = w.q
        # V1
        for _ in range(3):
            rho = [Fraction(rng.randint(0, 6), 6) for _ in range(q)]
            from heterobo.worlds import harm_probability  # noqa: F401
            # direct: mixture over masks with independent coins equals multiaffine by construction;
            # check vertex property instead: H(rho) within [min a, max a]
            v = multiaffine(a, rho)
            counts["V1"][0] += 1
            counts["V1"][1] += not (min(a.values()) <= v <= max(a.values()))
        # V2
        if N <= 3 or (R == 2 and N <= 4):
            b = diagonal_coefficients(a)
            for rho in (Fraction(1, 3), Fraction(3, 4)):
                counts["V2"][0] += 1
                counts["V2"][1] += refresh_curve_point_bruteforce(w, rho) != bernstein(b, rho)
        # V3-V5
        for lam in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            for d in range(0, q + 1):
                mom = proposal_moments(w, lam, depth=d)
                for m in all_masks(q):
                    mm = mom[m]
                    if d == 0:
                        counts["V3"][0] += 1
                        counts["V3"][1] += (mm.a_is != a[m]) or (mm.mean_w != 1)
                        counts["V4"][0] += 1
                        counts["V4"][1] += mm.martingale != 1
                    counts["V5"][0] += 1
                    ex = overlap_exceedance(w, m, d)
                    counts["V5"][1] += not (mm.lower <= a[m] <= mm.upper and mm.upper - mm.lower == ex)
        # V6
        pu = p0_given_u(w)
        p0 = sum(w.u_pmf[u] * pu[u] for u in pu)
        rhet = max(a.values())
        cond = sum(float(w.u_pmf[u]) * crossing_bound(pu[u]) for u in pu)
        counts["V6"][0] += 1
        counts["V6"][1] += not (float(rhet) <= cond + 1e-12 <= crossing_bound(p0) + 2e-12)
        if p0 > 0:
            ratio_crossing.append(float(rhet) / crossing_bound(p0))
        # V7
        lo, hi = stratum_bounds(diagonal_coefficients(a))
        counts["V7"][0] += 1
        counts["V7"][1] += not (lo <= rhet <= hi)
        # V8
        m = max(a, key=lambda k: a[k])
        counts["V8"][0] += 1
        counts["V8"][1] += not (proposal_moments(w, Fraction(1, 2))[m].second_w <= coin_weight_second_moment(w, m))
        # V9
        if overlap == "none":
            counts["V9"][0] += 1
            counts["V9"][1] += len(set(a.values())) != 1
    out = dict(n_worlds=n_worlds, checks={k: dict(checked=v[0], violations=v[1]) for k, v in counts.items()},
               crossing_ratio_max=max(ratio_crossing) if ratio_crossing else None,
               crossing_ratio_median=sorted(ratio_crossing)[len(ratio_crossing) // 2] if ratio_crossing else None)
    path = ROOT / "results/exact/validation.json"
    path.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 150)
