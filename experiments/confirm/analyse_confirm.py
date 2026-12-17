"""CONFIRMATORY analysis, exactly as protocols/STATISTICAL_ANALYSIS_PLAN.md and HYPOTHESES.md.

Per dataset x arm x centre r: CP bounds of h(r) (gamma each side), variance-adaptive local certificate
(U, L) on eta in {0.05,...,0.25}; robust(eta) := U(eta) <= alpha; certified flip := UCB(h(r)) <= alpha < L(eta).
Hypotheses (one-sided exact binomial vs p0 = 0.6, Holm at 0.05 over the three):
  H3'  classification panel, transfer arm, r = 0.5:  #robust(0.10) among scalar-safe
  H5a  classification panel, ICM arm,      r = 0.5
  H5b  regression panel,     transfer arm, r = 0.5
H2 (descriptive): certified flips over both panels, arms and centres, exact 95% CI.
E1 (exploratory): robust(0.10) rate among scalar-safe datasets with vs without an endpoint flip
(h(0) > alpha >= h(1) from the 400-episode endpoint runs), Fisher exact test.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta, binomtest, fisher_exact

ROOT = Path(__file__).resolve().parents[2]
import os  # noqa: E402
BASE = Path(os.environ.get("HETEROBO_CONFIRM_DIR", ROOT / "results/confirm"))   # dry runs use another directory
sys.path.insert(0, str(ROOT / "src"))
from heterobo.certificates import Records, box_certificate, kappa  # noqa: E402

R, GAMMA, ALPHA, P0, ETAS = 10, 0.05, 0.10, 0.6, (0.05, 0.1, 0.15, 0.2, 0.25)


def cp(x, n, g):
    return (0.0 if x == 0 else float(beta.ppf(g, x, n - x + 1)), 1.0 if x == n else float(beta.ppf(1 - g, x + 1, n - x)))


def per_record(task):
    rows = []
    for f in sorted((BASE / f"records_{task}").glob("*.npz")):
        key, lam = f.stem.split("__l")
        z = np.load(f)
        lam = float(lam)
        for arm in ("transfer", "icm"):
            rec = Records.from_coincidences(z[f"{arm}_D"], z[f"{arm}_shared"], z[f"{arm}_coinc"], R, lam)
            x, n = int(rec.D.sum()), rec.n
            lo, hi = cp(x, n, GAMMA)
            box = box_certificate(rec, GAMMA, ETAS, kappa(1 / R, lam), 1 / R, pis=[1 / R])
            rows.append(dict(task=task, dataset=key, arm=arm, centre=lam, n=n, h=x / n, lcb=lo, ucb=hi,
                             M_mean=float(rec.shared.sum(1).mean()),
                             U={str(e): box[str(e)]["U"] for e in ETAS}, L={str(e): box[str(e)]["L"] for e in ETAS}))
    return rows


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def main():
    rows = per_record("classification") + per_record("regression")
    def test(task, arm):
        S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == 0.5 and r["ucb"] <= ALPHA]
        k = sum(r["U"]["0.1"] <= ALPHA for r in S)
        p = float(binomtest(k, len(S), P0, alternative="greater").pvalue) if S else 1.0
        return dict(n_scalar_safe=len(S), robust=k, proportion=k / len(S) if S else None, p=p)
    H = {"H3'": test("classification", "transfer"), "H5a": test("classification", "icm"), "H5b": test("regression", "transfer")}
    adj = holm([H[h]["p"] for h in H])
    for h, a in zip(H, adj):
        H[h]["p_holm"], H[h]["supported"] = float(a), bool(a < 0.05)
    flips = [r for r in rows if r["ucb"] <= ALPHA and any(r["L"][str(e)] > ALPHA for e in ETAS)]
    k, n = len(flips), len(rows)
    H2 = dict(certified_flips=k, combinations=n, ci95=[float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0,
                                                    float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0])
    E1 = {}
    for task in ("classification", "regression"):
        if not (BASE / f"endpoints_{task}.json").exists():
            continue
        ep = json.loads((BASE / f"endpoints_{task}.json").read_text())
        for arm in ("transfer", "icm"):
            S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == 0.5 and r["ucb"] <= ALPHA]
            fl = lambda r: ep[r["dataset"]]["endpoints"] and ep[r["dataset"]]["endpoints"][arm]["0"] > ALPHA >= ep[r["dataset"]]["endpoints"][arm]["1"]
            a = sum(1 for r in S if fl(r) and r["U"]["0.1"] <= ALPHA); b = sum(1 for r in S if fl(r)) - a
            c = sum(1 for r in S if not fl(r) and r["U"]["0.1"] <= ALPHA); d = sum(1 for r in S if not fl(r)) - c
            E1[f"{task}:{arm}"] = dict(flip_robust=a, flip_not=b, noflip_robust=c, noflip_not=d,
                                      fisher_p=float(fisher_exact([[a, b], [c, d]], alternative="less")[1]) if (a + b) and (c + d) else None)
    out = dict(note="CONFIRMATORY analysis per frozen protocol", alpha=ALPHA, gamma=GAMMA, p0=P0,
               hypotheses=H, H2_descriptive=H2, E1_exploratory=E1, rows=rows)
    (BASE / "analysis_confirm.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(dict(hypotheses=H, H2=H2, E1=E1), indent=1))


if __name__ == "__main__":
    main()
