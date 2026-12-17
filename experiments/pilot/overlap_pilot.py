"""DEVELOPMENT pilot (exploratory, data already analysed in coupled-harm-bo): effective overlap on real HPO.

For a fixed subset of P1 datasets (regime 'nearest', frozen phase-3 policies, tables, sources, cost and
seeds of coupled-harm-bo@1016968, imported read-only), we regenerate episodes under the overlap proposal Q
(lambda = 1/2) and record, per episode and arm:
  * A's influential shared set S_A = A's post-prefix reads 4..14 (the 15th read cannot change C_A);
  * for B's slots t = 0..10 (reads 4..14): shared indicator and split-index coincidence with A;
  * D = 1{round(C_B,7) - round(C_A,7) > delta} (phase-3 convention).
Outputs results/pilot/overlap_pilot.json: distribution of M per arm, weight moments, IS estimates of the
all-refresh and all-keep masks (sanity: compare with h(0), h(1) of the original analysis), max_m hat a_m
by certified branch and bound, and the Maurer upper certificate with truncation depths d in a fixed grid.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from heterobo.branch_bound import maximize  # noqa: E402
from reference.adapters.upstream import import_study, upstream_root  # noqa: E402

C, E = import_study()
R = 10
Q_SLOTS = C.BUDGET - C.PREFIX - 1          # 11
W_KEEP_COINC, W_REF_COINC = 2 * R / (R + 1), 2 / (R + 1)
V_R = 2 * R / (R + 1)
D_GRID = (3, 5, 7, 9, 11)
ETA_GRID = (0.05, 0.1, 0.15, 0.2, 0.25)
KAPPA = 4 * (R - 1) / (R + 1)            # centre r = 1/2, uniform marginals (Section 7.7)


def episode_records(U_t, U_s, panel, target, n_eps, arms, seed_tag, lam=0.5):
    pol = E.Policies(U_s)
    f = U_t.mean(1)
    n = len(E.GRID)
    out = {a: [] for a in arms}
    for m in range(n_eps):
        rng = np.random.default_rng(C.seed_of(seed_tag, panel, target, m))
        prefix = rng.choice(n, C.PREFIX, replace=False)
        xi = rng.integers(0, R, n)
        fresh = rng.integers(0, R, n)
        coin = rng.random(n) < lam
        traj_a = pol.run("local", U_t[np.arange(n), xi], prefix)
        ca = round(E.cost(traj_a, f), 7)
        S_A = set(traj_a[C.PREFIX:C.BUDGET - 1])          # influential post-prefix reads of A
        eta = np.where([(j in S_A) and coin[j] for j in range(n)], xi, fresh)   # proposal Q (per-config = per-slot)
        eta[prefix] = xi[prefix]
        obs = U_t[np.arange(n), eta]
        for arm in arms:
            traj_b = pol.run(arm, obs, prefix)
            cb = round(E.cost(traj_b, f), 7)
            slots = traj_b[C.PREFIX:C.PREFIX + Q_SLOTS]
            shared = [int(j in S_A) for j in slots]
            coinc = [int(eta[j] == xi[j]) for j in slots]
            out[arm].append(dict(D=int(cb - ca > C.DELTA), shared=shared, coinc=coinc))
    return out


def weights(rec):
    w0 = np.ones(Q_SLOTS)
    w1 = np.ones(Q_SLOTS)
    for t, (s, c) in enumerate(zip(rec["shared"], rec["coinc"])):
        if s:
            w0[t], w1[t] = (W_REF_COINC, W_KEEP_COINC) if c else (2.0, 0.0)
    return w0, w1


def truncated_rows(recs, d):
    """Rows of the truncated upper estimator: W^{(d)} [D 1{M<=d} + 1{M>d}] (factors after the d-th shared slot = 1)."""
    c, W0, W1 = [], [], []
    for r in recs:
        w0, w1 = weights(r)
        M = sum(r["shared"])
        if M > d:
            k = 0
            for t in range(Q_SLOTS):
                if r["shared"][t]:
                    k += 1
                    if k > d:
                        w0[t] = w1[t] = 1.0
            val = 1.0
        else:
            val = float(r["D"])
        c.append(val)
        W0.append(w0)
        W1.append(w1)
    return np.array(c) / len(recs), np.array(W0), np.array(W1)


def analyse(recs, gamma):
    n = len(recs)
    M = np.array([sum(r["shared"]) for r in recs])
    res = dict(n=n, M_mean=float(M.mean()), M_quantiles={str(p): float(np.quantile(M, p)) for p in (0.1, 0.5, 0.9, 1.0)})
    c, W0, W1 = truncated_rows(recs, Q_SLOTS)          # untruncated
    allkeep = float((c * W1.prod(1)).sum())
    allref = float((c * W0.prod(1)).sum())
    res.update(is_all_refresh=allref, is_all_keep=allkeep)
    certs = {}
    L = Q_SLOTS * math.log(2) + math.log(len(D_GRID) / gamma)
    for d in D_GRID:
        c, W0, W1 = truncated_rows(recs, d)
        t0 = time.time()
        bb = maximize(c, W0, W1, max_nodes=200000)
        radius = math.sqrt(2 * V_R**d * L / n)
        certs[str(d)] = dict(max_hat_upper=bb.upper, argmax="".join(map(str, bb.argmax)), bb_complete=bb.complete,
                             bb_nodes=bb.nodes, bb_seconds=time.time() - t0, radius=radius,
                             certificate=min(1.0, bb.upper + radius))
    res["certificates"] = certs
    res["best_certificate"] = min(v["certificate"] for v in certs.values())
    # local box certificate around rho = 1/2 (Section 7.7): sup over prod [1/2 - eta, 1/2 + eta]
    c, W0, W1 = truncated_rows(recs, Q_SLOTS)
    res["H_half"] = float(c.sum())                     # = plain harm frequency under Q = h(1/2) estimate
    Lb = Q_SLOTS * math.log(2) + math.log(len(ETA_GRID) / gamma)
    local = {}
    for eta in ETA_GRID:
        lo, hi = 0.5 - eta, 0.5 + eta
        V0 = lo * W1 + (1 - lo) * W0
        V1 = hi * W1 + (1 - hi) * W0
        bb = maximize(c, V0, V1, max_nodes=200000)
        radius = math.sqrt(2 * (1 + KAPPA * eta**2) ** Q_SLOTS * Lb / n)
        local[str(eta)] = dict(max_hat_upper=bb.upper, bb_complete=bb.complete, radius=radius,
                               certificate=min(1.0, bb.upper + radius))
    res["local_box"] = local
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", type=int, default=8)
    ap.add_argument("--episodes", type=int, default=400)
    ap.add_argument("--gamma", type=float, default=0.05)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--keys", nargs="+", help="explicit dataset keys (overrides --datasets)")
    ap.add_argument("--lam", type=float, default=0.5, help="proposal keep probability (centre of the local box)")
    ap.add_argument("--out", type=Path, default=ROOT / "results/pilot/overlap_pilot.json")
    args = ap.parse_args()
    root = upstream_root()
    tables = {p.stem: np.array(json.loads(p.read_text())["U"])
              for p in sorted((root / "coupling_paper/results/confirmatory/tables/P1").glob("*.json"))}
    analysis = json.loads((root / "coupling_paper/results/confirmatory/analysis_P1.json").read_text())
    rows = {x["target"]: x for x in analysis["datasets"] if x["regime"] == "nearest"}
    keys = sorted(rows)
    rng = np.random.default_rng(20261216)
    chosen = sorted(args.keys) if args.keys else sorted(rng.choice(keys, args.datasets, replace=False).tolist())
    arms = ("transfer", "icm")
    report = dict(note="EXPLORATORY development pilot on data already analysed in coupled-harm-bo",
                  datasets=chosen, episodes=args.episodes, gamma=args.gamma, d_grid=D_GRID, per_dataset={})
    from multiprocessing import Pool
    tag = "hetero-pilot" if args.lam == 0.5 else f"hetero-pilot-lam{args.lam}"
    jobs = [(tables[k], tables[rows[k]["source"]], "P1", k, args.episodes, arms, tag, args.lam) for k in chosen]
    recdir = args.out.parent / "records"
    recdir.mkdir(parents=True, exist_ok=True)
    with Pool(args.workers) as pool:
        all_recs = pool.starmap(episode_records, jobs)
    for k, recs in zip(chosen, all_recs):
        src = rows[k]["source"]
        if args.lam != 0.5:            # records only; the built-in summary assumes lambda = 1/2
            np.savez_compressed(recdir / f"{k}.npz", lam=args.lam, **{f"{arm}_{f}": np.array([r[f] for r in recs[arm]], np.int8)
                                                                     for arm in arms for f in ("D", "shared", "coinc")})
            continue
        np.savez_compressed(recdir / f"{k}.npz", **{f"{arm}_{f}": np.array([r[f] for r in recs[arm]], np.int8)
                                                   for arm in arms for f in ("D", "shared", "coinc")})
        entry = {"source": src}
        for arm in arms:
            a = analyse(recs[arm], args.gamma)
            a["original_h0"] = rows[k]["stats"][arm]["h"]["0.0"]
            a["original_h1"] = rows[k]["stats"][arm]["h"]["1.0"]
            a["original_grid_max"] = max(rows[k]["stats"][arm]["h"].values())
            entry[arm] = a
        report["per_dataset"][k] = entry
        print(k, {arm: (round(entry[arm]["M_mean"], 2), round(entry[arm]["best_certificate"], 3),
                        {e: round(v["certificate"], 3) for e, v in entry[arm]["local_box"].items()}) for arm in arms}, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
