"""Phase 4 (Study C, computational part): exact maximization of the overlap estimate as q grows.

Synthetic estimator instances (n episodes, uniform R = 10 coincidence weights, harm rate 0.2) with three
overlap structures for the shared-slot scopes S_i:
  banded : S_i = a window of d consecutive slots (interaction width ~ d)
  random : S_i = a uniform random d-subset (width grows with q)
  pilot  : scopes resampled from the real pilot records (q = 11 only)
For each instance: variable elimination (exact; induced width w, max table), certified branch and bound
(node budget 2e5; complete or interrupted with [lower, upper]) and brute force when q <= 16.
Output results/exact/scalability.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from heterobo.branch_bound import brute_force, maximize  # noqa: E402
from heterobo.complexity import induced_width, ve_maximize  # noqa: E402

MAX_WIDTH = 22   # beyond this the exact tables do not fit in memory (2^(w+1) doubles)

R = 10
WC0, WC1, WN0, WN1 = 2 / (R + 1), 2 * R / (R + 1), 2.0, 0.0


def instance(rng, q, n, d, kind, pilot_scopes=None):
    W0, W1 = np.ones((n, q)), np.ones((n, q))
    for i in range(n):
        if kind == "banded":
            s = rng.integers(0, q - d + 1)
            scope = range(s, s + d)
        elif kind == "random":
            scope = rng.choice(q, d, replace=False)
        else:
            scope = np.nonzero(pilot_scopes[rng.integers(len(pilot_scopes))])[0]
        for t in scope:
            if rng.random() < (R + 1) / (2 * R):
                W0[i, t], W1[i, t] = WC0, WC1
            else:
                W0[i, t], W1[i, t] = WN0, WN1
    c = (rng.random(n) < 0.2).astype(float) / n
    return c, W0, W1


def main():
    rng = np.random.default_rng(20261216)
    rows = []
    pilot = np.concatenate([np.load(f)["transfer_shared"] for f in sorted((ROOT / "results/pilot/records").glob("*.npz"))])
    configs = [("pilot", 11, None)] + [(k, q, d) for k in ("banded", "random") for q in (12, 16, 24, 32, 48) for d in (3, 6)]
    for kind, q, d in configs:
        for rep in range(3):
            c, W0, W1 = instance(rng, q, 2000, d, kind, pilot)
            w = induced_width(c, W0, W1)
            t0 = time.time()
            ve = ve_maximize(c, W0, W1) if w <= MAX_WIDTH else None
            t_ve = time.time() - t0
            t0 = time.time()
            bb = maximize(c, W0, W1, max_nodes=200000)
            t_bb = time.time() - t0
            bf = brute_force(c, W0, W1)[0] if q <= 16 else None
            row = dict(kind=kind, q=q, d=d, rep=rep, ve_value=ve.value if ve else None, ve_width=w,
                       ve_max_table=ve.max_table if ve else None, ve_seconds=t_ve if ve else None,
                       bb_lower=bb.lower, bb_upper=bb.upper, bb_complete=bb.complete, bb_nodes=bb.nodes, bb_seconds=t_bb,
                       brute=bf)
            if ve and bf is not None:
                assert abs(ve.value - bf) < 1e-9
            if ve:
                assert bb.lower <= ve.value + 1e-9 and ve.value <= bb.upper + 1e-9
            rows.append(row)
            (ROOT / "results/exact/scalability.json").write_text(json.dumps(rows, indent=1))
            print(kind, q, d, rep, "VE w=", row["ve_width"], "t=%.3f" % (t_ve if ve else -1), "| BB", bb.complete,
                  bb.nodes, "gap=%.2e" % (bb.upper - bb.lower), "t=%.3f" % t_bb, flush=True)


if __name__ == "__main__":
    main()
