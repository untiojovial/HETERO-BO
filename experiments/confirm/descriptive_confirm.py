"""DESCRIPTIVE outputs pre-specified in protocols/STATISTICAL_ANALYSIS_PLAN.md that analyse_confirm.py does not
print: per-centre summaries (r = 0.5 and r = 0.9), the truncated global certificate (step 5, d in {3,..,11}),
the Lipschitz comparator of the pilot, the sanity check E_Q[W] ~ 1, and the withdrawn H4 (exploratory).
No hypothesis test is performed here; nothing in this file feeds H3', H5a, H5b or H2.
Written after the confirmatory analysis was run (the items were pre-specified, their code was not)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from heterobo.certificates import Records, global_certificate  # noqa: E402

BASE = ROOT / "results/confirm"
R, Q, GAMMA, ALPHA, ETAS = 10, 11, 0.05, 0.10, ("0.05", "0.1", "0.15", "0.2", "0.25")


def main():
    A = json.loads((BASE / "analysis_confirm.json").read_text())
    rows = A["rows"]
    extra = {}
    for task in ("classification", "regression"):
        for f in sorted((BASE / f"records_{task}").glob("*.npz")):
            key, lam = f.stem.split("__l")
            z = np.load(f)
            for arm in ("transfer", "icm"):
                rec = Records.from_coincidences(z[f"{arm}_D"], z[f"{arm}_shared"], z[f"{arm}_coinc"], R, float(lam))
                g = global_certificate(rec, GAMMA, (3, 5, 7, 9, 11), 2 * R / (R + 1)) if lam == "0.5" else None
                extra[(task, key, arm, float(lam))] = dict(
                    EW_refresh=float(np.prod(rec.W0, 1).mean()), EW_keep=float(np.prod(rec.W1, 1).mean()),
                    global_cert=g.value if g else None)
    summ = {}
    for task in ("classification", "regression"):
        for arm in ("transfer", "icm"):
            for c in (0.5, 0.9):
                S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == c]
                safe = [r for r in S if r["ucb"] <= ALPHA]
                eta_cert = lambda r: max([float(e) for e in ETAS if r["U"][e] <= ALPHA], default=0.0)
                X = [extra[(task, r["dataset"], arm, c)] for r in S]
                s = dict(datasets=len(S), scalar_safe=len(safe), scalar_unsafe=sum(r["lcb"] > ALPHA for r in S),
                         robust_given_scalar_safe={e: sum(r["U"][e] <= ALPHA for r in safe) for e in ETAS},
                         certified_flips=sum(any(r["L"][e] > ALPHA for e in ETAS) for r in safe),
                         inconclusive_010=sum(r["U"]["0.1"] > ALPHA >= r["L"]["0.1"] for r in safe),
                         eta_cert_median_safe=float(np.median([eta_cert(r) for r in safe])) if safe else None,
                         lipschitz_comparator_010=sum(r["ucb"] + Q * 0.10 <= ALPHA for r in S),
                         EW_refresh_median=float(np.median([x["EW_refresh"] for x in X])),
                         EW_keep_median=float(np.median([x["EW_keep"] for x in X])),
                         EW_refresh_range=[float(min(x["EW_refresh"] for x in X)), float(max(x["EW_refresh"] for x in X))])
                if c == 0.5:
                    s["global_certified_safe"] = sum(x["global_cert"] <= ALPHA for x in X)
                    s["global_cert_median"] = float(np.median([x["global_cert"] for x in X]))
                    if len({eta_cert(r) for r in safe}) > 1:
                        rho, p = spearmanr([eta_cert(r) for r in safe], [r["M_mean"] for r in safe])
                        s["H4_exploratory_spearman_eta_cert_vs_M"] = dict(rho=float(rho), p=float(p), n=len(safe))
                summ[f"{task}:{arm}:r={c}"] = s
    out = dict(note="DESCRIPTIVE / EXPLORATORY outputs pre-specified in the SAP; no tests", summary=summ)
    (BASE / "descriptive_confirm.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
