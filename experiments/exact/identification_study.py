"""Phase 2 (identification): tightness of the realizability bounds on R_het (exact inputs).

For random adaptive-tree worlds (several overlap regimes, marginals, supports and prefixes) and the GP
micro-worlds of gp_realizability.py, compute R_het, R_hom and the upper bounds
  prop4       : max_k min(1, binom(q,k) b_k)                  (scalar curve only)
  crossing    : E_U sqrt(2 p0(U))                             (one scalar per u)
  makarov     : E_U Makarov(F_A|U, F_B|U)                     (marginals)
  swap_single : E_U min(Mak, sqrt(2p0), pair_hi - lower(a_m̄)) (marginals + swap identity)
  lp          : LP combining the scalar curve, per-mask intervals and the swap pair constraints
and checks validity (bound >= R_het, 0 violations required).  Output results/exact/identification.json.
"""
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from heterobo.realizability import identification_summary  # noqa: E402
from heterobo.trajectories import random_world  # noqa: E402
from heterobo.worlds import mask_risks  # noqa: E402

KEYS = ("prop4", "crossing", "makarov", "swap_single", "lp")


def main(n_worlds=240, gp=0):
    rows = []
    for i in range(n_worlds):
        w = random_world(5000 + i, N=3 + (i % 2), R=2 + (i % 3 == 0), depth_a=2, depth_b=3, n_u=1 + (i % 4 == 0),
                         uniform=i % 2 == 0, overlap=["mixed", "full", "none"][i % 3], costs=(0, 1, 2))
        a = mask_risks(w)
        s = identification_summary(w, a)
        s.update(seed=5000 + i, kind="tree", overlap=["mixed", "full", "none"][i % 3])
        rows.append(s)
    if gp:
        from experiments.exact.gp_realizability import instance
        for seed in range(gp):
            w = instance(seed, N=10, R=3, q=3)
            a = mask_risks(w)
            s = identification_summary(w, a)
            s.update(seed=seed, kind="gp")
            rows.append(s)
    out = dict(n=len(rows), violations={k: sum(r[k] < r["R_het"] - 1e-9 for r in rows) for k in KEYS})
    for kind in ("tree", "gp"):
        R = [r for r in rows if r["kind"] == kind and r["R_het"] > 0]
        if not R:
            continue
        out[kind] = dict(
            n_positive=len(R),
            median_ratio={k: st.median(r[k] / r["R_het"] for r in R) for k in KEYS},
            uniquely_best={k: sum(all(r[k] < r[kk] - 1e-9 for kk in KEYS if kk != k) for r in R) for k in KEYS},
            swap_strictly_below_makarov=sum(r["swap_single"] < r["makarov"] - 1e-9 for r in R),
            makarov_strictly_below_prop4=sum(r["makarov"] < r["prop4"] - 1e-9 for r in R),
            prop4_strictly_below_makarov=sum(r["prop4"] < r["makarov"] - 1e-9 for r in R),
            lp_strictly_better_than_all_marginal=sum(r["lp"] < min(r["prop4"], r["makarov"], r["crossing"]) - 1e-9 for r in R),
            lp_tight=sum(abs(r["lp"] - r["R_het"]) < 1e-9 for r in R),
            gap_positive=sum(r["R_het"] - r["R_hom"] > 1e-12 for r in R),
            certify_010={k: sum(r[k] <= 0.10 for r in R) for k in KEYS},
            truly_safe_010=sum(r["R_het"] <= 0.10 for r in R))
    out["rows"] = rows
    (ROOT / "results/exact/identification.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 240, int(sys.argv[2]) if len(sys.argv) > 2 else 0)
