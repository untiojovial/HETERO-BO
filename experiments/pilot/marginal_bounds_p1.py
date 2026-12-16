"""EXPLORATORY (development data already analysed in coupled-harm-bo): unconditional marginal bounds on R_het.

Every heterogeneous mask induces a coupling of the unconditional marginals of C_A and C_B (mask-invariant), so
R_het <= Makarov(F_A, F_B) (sharp over couplings) and R_het <= sqrt(2 p_perp) (independent prefixes).  Inputs:
the stored phase-3 episodes (C_A and C_B at rho = 0, 200 episodes, P1 'nearest', delta = 0.005, costs rounded
to 1e-7 as in the original).  Finite-sample validity: DKW bands with Massart's constant (gamma/2 each) give a
conservative upper bound for Makarov (it is monotone in both CDFs).  Output: results/pilot/marginal_bounds_p1.json.
"""
import glob
import gzip
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import upstream_root  # noqa: E402

DELTA, ALPHA, GAMMA = 0.005, 0.10, 0.05


def makarov_up(a, b, delta, eps_a=0.0, eps_b=0.0):
    """1 - max(0, sup_w [F_B(w) - eps_b] - [F_A((w-delta)^-) + eps_a]) with empirical CDFs (conservative band)."""
    a, b = sorted(a), sorted(b)
    na, nb = len(a), len(b)
    import bisect
    best = 0.0
    for w in b:
        FB = bisect.bisect_right(b, w) / nb
        FA = bisect.bisect_left(a, w - delta) / na
        best = max(best, (FB - eps_b) - (FA + eps_a))
    return 1 - max(0.0, best)


def main():
    root = upstream_root()
    files = sorted(glob.glob(str(root / "coupling_paper/results/confirmatory/episodes/P1/*__nearest.json.gz")))
    rows = []
    for f in files:
        d = json.load(gzip.open(f, "rt"))
        if "excluded" in d:
            continue
        ca = d["c0"]
        n = len(ca)
        eps = math.sqrt(math.log(2 / (GAMMA / 2)) / (2 * n))        # DKW-Massart, gamma/2 per CDF
        r = dict(target=d["target"])
        for arm in ("transfer", "icm"):
            cb = d["costs"][arm]["0.0"]
            pperp = sum(1 for x in ca for y in cb if round(y - x, 7) > DELTA) / n**2
            r[arm] = dict(makarov_plugin=makarov_up(ca, cb, DELTA), makarov_dkw=makarov_up(ca, cb, DELTA, eps, eps),
                          crossing_plugin=min(1, math.sqrt(2 * pperp)), h0=d and sum(
                              1 for x, y in zip(ca, cb) if round(y - x, 7) > DELTA) / n)
        rows.append(r)
    summ = {}
    for arm in ("transfer", "icm"):
        for k in ("makarov_plugin", "makarov_dkw", "crossing_plugin"):
            v = sorted(r[arm][k] for r in rows)
            summ[f"{arm}:{k}"] = dict(median=v[len(v) // 2], certify_010=sum(x <= ALPHA for x in v), n=len(v))
    out = dict(note="EXPLORATORY; unconditional marginal bounds valid for every heterogeneous mask", summary=summ, rows=rows)
    (ROOT / "results/pilot/marginal_bounds_p1.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
