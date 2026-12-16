"""Authoritative analysis of the overlap pilot records (results/pilot/records/*.npz).

Certificates use the fixed-target Maurer radius (no union over masks; union over the K pre-specified variants
only), as corrected after the adversarial review (audits/POPPER_report.md, finding B):
  * global: R_het <= max_m hat U^{(d)}_m + sqrt(2 v_R^d log(K/gamma)/n), d in D_GRID (K = 5);
  * local box around rho = 1/2: sup_{|rho_t - 1/2| <= eta} H <= max_vertices hat H + sqrt(2 (1+kappa eta^2)^q log(K/gamma)/n).
The certificates are valid upper bounds (type-I error <= gamma per curve); their precision is not guaranteed.
EXPLORATORY: development data already analysed in coupled-harm-bo.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from heterobo.branch_bound import maximize  # noqa: E402

R, Q = 10, 11
V_R = 2 * R / (R + 1)
KAPPA = 4 * (R - 1) / (R + 1)
D_GRID = (3, 5, 7, 9, 11)
ETA_GRID = (0.05, 0.1, 0.15, 0.2, 0.25)
GAMMA = 0.05


def rows(D, S, C, d):
    n = len(D)
    w0 = np.where(S == 1, np.where(C == 1, 2 / (R + 1), 2.0), 1.0)
    w1 = np.where(S == 1, np.where(C == 1, 2 * R / (R + 1), 0.0), 1.0)
    M = S.sum(1)
    rank = np.cumsum(S, axis=1)
    cut = (S == 1) & (rank > d)
    w0 = np.where(cut, 1.0, w0)
    w1 = np.where(cut, 1.0, w1)
    c = np.where(M > d, 1.0, D.astype(float)) / n
    return c, w0, w1


def main():
    summary = json.loads((ROOT / "results/pilot/overlap_pilot.json").read_text())
    out = dict(note="EXPLORATORY; fixed-target Maurer radius; see docstring", gamma=GAMMA, per_dataset={})
    for f in sorted((ROOT / "results/pilot/records").glob("*.npz")):
        z = np.load(f)
        k = f.stem
        entry = {}
        for arm in ("transfer", "icm"):
            D, S, C = z[f"{arm}_D"], z[f"{arm}_shared"], z[f"{arm}_coinc"]
            n = len(D)
            M = S.sum(1)
            e = dict(n=n, M_mean=float(M.mean()), M_q90=float(np.quantile(M, 0.9)),
                     h_half_hat=float(D.mean()),
                     original_h0=summary["per_dataset"][k][arm]["original_h0"],
                     original_h1=summary["per_dataset"][k][arm]["original_h1"],
                     original_grid_max=summary["per_dataset"][k][arm]["original_grid_max"])
            c, w0, w1 = rows(D, S, C, Q)
            e["is_all_refresh"] = float((c * w0.prod(1)).sum())
            e["is_all_keep"] = float((c * w1.prod(1)).sum())
            glob = {}
            for d in D_GRID:
                c, w0, w1 = rows(D, S, C, d)
                bb = maximize(c, w0, w1, max_nodes=200000)
                r = math.sqrt(2 * V_R**d * math.log(len(D_GRID) / GAMMA) / n)
                glob[str(d)] = dict(max_hat_upper=bb.upper, complete=bb.complete, radius=r, cert=min(1.0, bb.upper + r))
            e["global"] = glob
            e["global_best"] = min(v["cert"] for v in glob.values())
            c, w0, w1 = rows(D, S, C, Q)
            loc = {}
            for eta in ETA_GRID:
                lo, hi = 0.5 - eta, 0.5 + eta
                bb = maximize(c, lo * w1 + (1 - lo) * w0, hi * w1 + (1 - hi) * w0, max_nodes=200000)
                r = math.sqrt(2 * (1 + KAPPA * eta**2) ** Q * math.log(len(ETA_GRID) / GAMMA) / n)
                loc[str(eta)] = dict(max_hat_upper=bb.upper, complete=bb.complete, radius=r, cert=min(1.0, bb.upper + r))
            e["local_box"] = loc
            entry[arm] = e
        out["per_dataset"][k] = entry
        print(k, {a: (round(entry[a]["M_mean"], 2), round(entry[a]["h_half_hat"], 3),
                      round(entry[a]["global_best"], 3), {x: round(v["cert"], 3) for x, v in entry[a]["local_box"].items()})
                  for a in entry})
    (ROOT / "results/pilot/pilot_analysis.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
