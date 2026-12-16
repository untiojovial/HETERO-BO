"""Phase 5 / Study A item 6: empirical coverage of the certification pipeline on exactly known worlds.

Worlds: random adaptive-tree worlds (overlap regimes, uniform and non-uniform marginals, prefixes) and GP
micro-worlds with the archived policies.  For each world the exact R_het (max over masks) and the exact supremum
over each box prod[1/2-eta, 1/2+eta] (multiaffine extremum at the box vertices) are known.  Episodes are drawn
i.i.d. from the exact path law (simulate.path_table).  For n in N_GRID and REPS repetitions we record
  * global: failure = certificate < R_het                       (target rate <= gamma)
  * box U : failure = U < sup_box                               (target <= gamma)
  * box [L, U]: failure = sup_box outside [L, U]                (target <= 2 gamma)
  * unbiasedness: mean over repetitions of hat a_m vs a_m (z-scores)
Output results/exact/coverage.json.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from heterobo.certificates import box_certificate, global_certificate, kappa  # noqa: E402
from heterobo.masks import all_masks, box_vertices, multiaffine  # noqa: E402
from heterobo.simulate import path_table  # noqa: E402
from heterobo.trajectories import random_world  # noqa: E402
from heterobo.worlds import mask_risks  # noqa: E402

GAMMA = 0.05
N_GRID = (300, 3000)
REPS = 200
ETAS = (0.1, 0.2)


def world_list():
    ws = []
    for i in range(18):
        w = random_world(9000 + i, N=4, R=2 + (i % 2), depth_a=2, depth_b=3, n_u=1 + (i % 3 == 0),
                         uniform=i % 2 == 0, overlap=["mixed", "full", "none"][i % 3])
        ws.append(("tree", 9000 + i, w))
    from experiments.exact.gp_realizability import instance
    for seed in (13, 17, 28):
        ws.append(("gp", seed, instance(seed, N=10, R=3, q=3)))
    return ws


def main():
    rng = np.random.default_rng(20261216)
    rows = []
    for kind, seed, w in world_list():
        a = mask_risks(w)
        rhet = float(max(a.values()))
        pi_min = min(float(p) for pmf in w.pmfs for p in pmf.values() if p > 0)
        v = 2 / (1 + pi_min)
        kap = kappa(pi_min)
        sup_box = {eta: float(max(multiaffine(a, vtx) for vtx in box_vertices([F(1, 2) - F(eta).limit_denominator(100)] * w.q,
                                                                               [F(1, 2) + F(eta).limit_denominator(100)] * w.q)))
                   for eta in ETAS}
        table = path_table(w)
        masks = all_masks(w.q)
        for n in N_GRID:
            fail_g = fail_u = fail_lu = 0
            gvals, uvals = [], []
            est = np.zeros(len(masks))
            for _ in range(REPS):
                rec = table.sample(n, rng)
                g = global_certificate(rec, GAMMA, (1, 2, w.q), v)
                fail_g += g.value < rhet - 1e-12
                gvals.append(g.value)
                bx = box_certificate(rec, GAMMA, ETAS, kap, pi_min)
                for eta in ETAS:
                    U, L = bx[str(eta)]["U"], bx[str(eta)]["L"]
                    fail_u += U < sup_box[eta] - 1e-12
                    fail_lu += not (L - 1e-12 <= sup_box[eta] <= U + 1e-12)
                uvals.append(bx[str(ETAS[0])]["U"])
                for k, m in enumerate(masks):
                    est[k] += float((rec.D * np.where(np.array(m)[None, :] == 1, rec.W1, rec.W0).prod(1)).mean())
            est /= REPS
            exact = np.array([float(a[m]) for m in masks])
            rows.append(dict(kind=kind, seed=seed, q=w.q, n=n, R_het=rhet, sup_box={str(e): s for e, s in sup_box.items()},
                             fail_global=fail_g / REPS, fail_box_U=fail_u / (REPS * len(ETAS)),
                             fail_box_LU=fail_lu / (REPS * len(ETAS)), mean_global=float(np.mean(gvals)),
                             mean_box_U_eta01=float(np.mean(uvals)), max_abs_bias=float(np.max(np.abs(est - exact)))))
            r = rows[-1]
            print(kind, seed, "n", n, "R_het %.3f" % rhet, "fail g/U/LU", r["fail_global"], r["fail_box_U"], r["fail_box_LU"],
                  "mean cert %.3f box %.3f" % (r["mean_global"], r["mean_box_U_eta01"]), "bias %.4f" % r["max_abs_bias"], flush=True)
            (ROOT / "results/exact/coverage.json").write_text(json.dumps(rows, indent=1))
    summ = {str(n): dict(max_fail_global=max(r["fail_global"] for r in rows if r["n"] == n),
                         max_fail_box_U=max(r["fail_box_U"] for r in rows if r["n"] == n),
                         max_fail_box_LU=max(r["fail_box_LU"] for r in rows if r["n"] == n),
                         median_global_excess=float(np.median([r["mean_global"] - r["R_het"] for r in rows if r["n"] == n])))
            for n in N_GRID}
    (ROOT / "results/exact/coverage.json").write_text(json.dumps(dict(summary=summ, gamma=GAMMA, reps=REPS, rows=rows), indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
