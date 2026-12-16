"""Phase 3 ablations (exact, Section 21 items 1-3): what produces the gain of the overlap reuse?

For random adaptive worlds, with D the harm indicator and all 2^q chronological masks:
  overlap(λ)   : max_m E_Q[D W_m^2] for the overlap proposal, λ in {1/4, 1/2, 3/4}
  full_is      : max_m E_Q[D W_m^2] when every influential revelation is mixed (no elimination of non-shared)
  coin         : max_m E_Q[W'^2] with the unmarginalized coin weight (upper bound on E[D W'^2])
  direct_total : 2^q * max_m a_m(1-a_m)  (variance budget of estimating every mask separately)
Reported: medians over worlds of the ratios to overlap(1/2), and the reuse efficiency
direct_total / overlap(1/2) (> 1 means one reused sample beats 2^q separate ones at equal precision).
Output: results/exact/reuse_ablation.json
"""
import json
import statistics as st
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from heterobo.importance import coin_weight_second_moment, proposal_moments  # noqa: E402
from heterobo.masks import all_masks  # noqa: E402
from heterobo.reuse import general_paths, rule_weight  # noqa: E402
from heterobo.trajectories import random_world  # noqa: E402
from heterobo.worlds import mask_risks  # noqa: E402


def max_dw2(world, lam, full_is=False):
    paths = list(general_paths(world, lam, full_is))
    best = F(0)
    for m in all_masks(world.q):
        s = sum((p.prob * p.harm * rule_weight(p, lambda t, j, h, m=m: m[t]) ** 2 for p in paths), F(0))
        best = max(best, s)
    return best


def main(n=120):
    rows = []
    for i in range(n):
        overlap = ["mixed", "full", "none"][i % 3]
        w = random_world(7000 + i, N=4, R=2 + (i % 2), depth_a=2, depth_b=3 + (i % 4 == 0), n_u=1 + (i % 3 == 0),
                         uniform=i % 2 == 0, overlap=overlap)
        a = mask_risks(w)
        base = max_dw2(w, F(1, 2))
        if base == 0:
            continue
        r = dict(seed=7000 + i, q=w.q, overlap=overlap, base=float(base),
                 lam_1_4=float(max_dw2(w, F(1, 4)) / base), lam_3_4=float(max_dw2(w, F(3, 4)) / base),
                 full_is=float(max_dw2(w, F(1, 2), True) / base),
                 coin=float(max(coin_weight_second_moment(w, m) for m in all_masks(w.q)) / base),
                 reuse_efficiency=float(2 ** w.q * max(x * (1 - x) for x in a.values()) / base),
                 max_overlap=max(mm.max_overlap for mm in proposal_moments(w, F(1, 2)).values()))
        rows.append(r)
    summ = {}
    for key in ("lam_1_4", "lam_3_4", "full_is", "coin", "reuse_efficiency"):
        v = [r[key] for r in rows]
        summ[key] = dict(median=st.median(v), min=min(v), max=max(v), frac_gt_1=sum(x > 1 + 1e-12 for x in v) / len(v))
    by = {}
    for ov in ("none", "mixed", "full"):
        v = [r["reuse_efficiency"] for r in rows if r["overlap"] == ov]
        by[ov] = dict(n=len(v), median_reuse_efficiency=st.median(v) if v else None)
    out = dict(n=len(rows), summary=summ, reuse_efficiency_by_overlap=by, rows=rows)
    (ROOT / "results/exact/reuse_ablation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(n=len(rows), summary=summ, by=by), indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 120)
