"""Phase 6: coverage of the variance-adaptive local certificate on the 21 exact worlds of coverage_study.py.

Failure = U_adaptive < sup over the box (target <= gamma).  Also reports the mean tightening relative to the
worst-case certificate.  Output results/exact/coverage_adaptive.json.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from experiments.exact.coverage_study import world_list  # noqa: E402
from heterobo.certificates import box_certificate, kappa  # noqa: E402
from heterobo.masks import box_vertices, multiaffine  # noqa: E402
from heterobo.simulate import path_table  # noqa: E402
from heterobo.worlds import mask_risks  # noqa: E402

GAMMA, REPS, N_GRID, ETAS = 0.05, 200, (300, 3000), (0.05, 0.1, 0.2)


def main():
    rng = np.random.default_rng(616)
    rows = []
    for kind, seed, w in world_list():
        a = mask_risks(w)
        masses = sorted({float(p) for pmf in w.pmfs for p in pmf.values() if p > 0})
        pi_min = masses[0]
        kap = kappa(pi_min)
        sup = {e: float(max(multiaffine(a, v) for v in box_vertices([F(1, 2) - F(e).limit_denominator(100)] * w.q,
                                                                     [F(1, 2) + F(e).limit_denominator(100)] * w.q)))
               for e in ETAS}
        table = path_table(w)
        for n in N_GRID:
            fails, tight = 0, []
            for _ in range(REPS):
                rec = table.sample(n, rng)
                ad = box_certificate(rec, GAMMA, ETAS, kap, pi_min, pis=masses)
                wc = box_certificate(rec, GAMMA, ETAS, kap, pi_min)
                for e in ETAS:
                    fails += ad[str(e)]["U"] < sup[e] - 1e-12
                    tight.append(wc[str(e)]["U"] - ad[str(e)]["U"])
            rows.append(dict(kind=kind, seed=seed, n=n, fail_rate=fails / (REPS * len(ETAS)),
                             mean_tightening=float(np.mean(tight)), sup={str(e): s for e, s in sup.items()}))
            print(kind, seed, n, "fail", rows[-1]["fail_rate"], "tightening %.4f" % rows[-1]["mean_tightening"], flush=True)
    summ = {str(n): dict(max_fail=max(r["fail_rate"] for r in rows if r["n"] == n),
                         median_tightening=float(np.median([r["mean_tightening"] for r in rows if r["n"] == n])))
            for n in N_GRID}
    (ROOT / "results/exact/coverage_adaptive.json").write_text(json.dumps(dict(summary=summ, rows=rows), indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
