"""Phase 6 pilot analysis (EXPLORATORY; development data already analysed in coupled-harm-bo).

Per dataset and arm (P1, 'nearest'), from overlap-proposal records (lambda = 1/2, which is exactly the
homogeneous coupling at rho = 1/2 in law):
  * scalar decision at rho = 1/2: one-sided Clopper-Pearson bounds of h(1/2) (gamma each side);
  * local heterogeneous certificate on prod[1/2 - eta, 1/2 + eta] (variance-adaptive upper bound U, two-sided L);
  * certified robustness radius eta_cert = largest eta in the grid with U(eta) <= alpha;
  * certified heterogeneity-sensitive decision: UCB(h(1/2)) <= alpha < L(eta) for some eta in the grid;
  * baseline: scalar UCB + q * eta (Lipschitz protection with the trivial influence bound I_t <= 1).
Output results/<dir>/phase6_analysis.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from heterobo.certificates import Records, box_certificate, global_certificate, kappa  # noqa: E402

R, Q = 10, 11
GAMMA, ALPHA = 0.05, 0.10
ETAS = (0.05, 0.1, 0.15, 0.2, 0.25)


def cp(x, n, g):
    lo = 0.0 if x == 0 else float(beta.ppf(g, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(1 - g, x + 1, n - x))
    return lo, hi


def main(directory):
    base = ROOT / "results" / directory
    rows = []
    for f in sorted((base / "records").glob("*.npz")):
        z = np.load(f)
        lam = float(z["lam"]) if "lam" in z else 0.5
        for arm in ("transfer", "icm"):
            rec = Records.from_coincidences(z[f"{arm}_D"], z[f"{arm}_shared"], z[f"{arm}_coinc"], R, lam)
            x, n = int(rec.D.sum()), rec.n
            lo, hi = cp(x, n, GAMMA)
            box = box_certificate(rec, GAMMA, ETAS, kappa(1 / R, lam), 1 / R, pis=[1 / R])
            g = global_certificate(rec, GAMMA, (3, 5, 7, 9, 11), 2 * R / (R + 1)) if lam == 0.5 else None
            eta_cert = max([e for e in ETAS if box[str(e)]["U"] <= ALPHA], default=0.0)
            unsafe = [e for e in ETAS if box[str(e)]["L"] > ALPHA]
            rows.append(dict(dataset=f.stem, arm=arm, n=n, h_half=x / n, scalar_lcb=lo, scalar_ucb=hi,
                             M_mean=float(rec.shared.sum(1).mean()),
                             box={str(e): dict(U=box[str(e)]["U"], L=box[str(e)]["L"]) for e in ETAS},
                             eta_cert=eta_cert, eta_unsafe=min(unsafe) if unsafe else None,
                             global_cert=g.value if g else None, centre=lam,
                             lipschitz_cert_010=[e for e in ETAS if hi + Q * e <= ALPHA]))
    summ = {}
    for arm in ("transfer", "icm"):
        A = [r for r in rows if r["arm"] == arm]
        safe = [r for r in A if r["scalar_ucb"] <= ALPHA]
        summ[arm] = dict(
            datasets=len(A),
            scalar_certified_safe=len(safe),
            scalar_certified_unsafe=sum(r["scalar_lcb"] > ALPHA for r in A),
            robust_at={str(e): sum(r["box"][str(e)]["U"] <= ALPHA for r in A) for e in ETAS},
            robust_given_scalar_safe={str(e): sum(r["box"][str(e)]["U"] <= ALPHA for r in safe) for e in ETAS},
            certified_flips=sum(r["eta_unsafe"] is not None and r["scalar_ucb"] <= ALPHA for r in A),
            inconclusive_at_010=sum(r["scalar_ucb"] <= ALPHA and r["box"]["0.1"]["U"] > ALPHA and r["box"]["0.1"]["L"] <= ALPHA for r in A),
            eta_cert_median=float(np.median([r["eta_cert"] for r in A])),
            global_certified=sum(r["global_cert"] is not None and r["global_cert"] <= ALPHA for r in A),
            lipschitz_certified=sum(len(r["lipschitz_cert_010"]) > 0 for r in A),
            spearman_eta_cert_vs_M=None)
        from scipy.stats import spearmanr
        if len({r["eta_cert"] for r in safe}) > 1:
            rho, p = spearmanr([r["eta_cert"] for r in safe], [r["M_mean"] for r in safe])
            summ[arm]["spearman_eta_cert_vs_M"] = dict(rho=float(rho), p=float(p), n=len(safe))
    out = dict(note="EXPLORATORY development pilot; per-curve error gamma; no multiplicity correction",
               alpha=ALPHA, gamma=GAMMA, summary=summ, rows=rows)
    (base / "phase6_analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pilot")
