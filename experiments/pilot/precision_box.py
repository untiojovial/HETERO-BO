"""EXPLORATORY: two-sided precision of the local box certificate on the pilot records (Phase 4).

For eta in a grid, an interval [L, U] for S = sup over the box prod[1/2-eta, 1/2+eta] of H:
  U = max_vertices hat H + sqrt(2 (1+kappa eta^2)^q log(K/gamma) / n)              (validity; Maurer)
  L = max_vertices hat H - [sqrt(2 s2 Lb / n) + 2 b Lb / (3 n)]                     (Bernstein, union over vertices)
with s2 = (1+kappa eta^2)^q, b = (1+2 eta)^q (weight range in the box), Lb = q log 2 + log(2K/gamma).
U - L is the achieved precision; the true sup lies in [L, U] with probability >= 1 - 2 gamma.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from heterobo.branch_bound import maximize  # noqa: E402

R, Q, GAMMA = 10, 11, 0.05
KAPPA = 4 * (R - 1) / (R + 1)
ETAS = (0.05, 0.1, 0.15, 0.2)


def main():
    out = {}
    for f in sorted((ROOT / "results/pilot/records").glob("*.npz")):
        z = np.load(f)
        res = {}
        for arm in ("transfer", "icm"):
            D, S, C = z[f"{arm}_D"].astype(float), z[f"{arm}_shared"], z[f"{arm}_coinc"]
            n = len(D)
            w0 = np.where(S == 1, np.where(C == 1, 2 / (R + 1), 2.0), 1.0)
            w1 = np.where(S == 1, np.where(C == 1, 2 * R / (R + 1), 0.0), 1.0)
            c = D / n
            rr = {}
            K = len(ETAS)
            for eta in ETAS:
                lo, hi = 0.5 - eta, 0.5 + eta
                bb = maximize(c, lo * w1 + (1 - lo) * w0, hi * w1 + (1 - hi) * w0, max_nodes=200000)
                s2, b = (1 + KAPPA * eta**2) ** Q, (1 + 2 * eta) ** Q
                U = min(1.0, bb.upper + math.sqrt(2 * s2 * math.log(K / GAMMA) / n))
                Lb = Q * math.log(2) + math.log(2 * K / GAMMA)
                L = max(0.0, bb.lower - (math.sqrt(2 * s2 * Lb / n) + 2 * b * Lb / (3 * n)))
                rr[str(eta)] = dict(L=L, U=U, width=U - L, max_hat=bb.lower, complete=bb.complete)
            res[arm] = rr
        out[f.stem] = res
    summ = {arm: {str(eta): dict(median_width=float(np.median([out[k][arm][str(eta)]["width"] for k in out])))
                  for eta in ETAS} for arm in ("transfer", "icm")}
    (ROOT / "results/pilot/precision_box.json").write_text(json.dumps(dict(summary=summ, per_dataset=out), indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
