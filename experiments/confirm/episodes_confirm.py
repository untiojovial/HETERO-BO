"""CONFIRMATORY episodes (protocols/STATISTICAL_ANALYSIS_PLAN.md).

Per accepted dataset: source = coupled-harm-bo 'nearest' rule within the confirmatory pool of the same task
(episodes.choose_source, metafeatures of the manifest).  Arms: transfer mixture and ICM 0.5 (frozen policies).
  * overlap-proposal records, n = 3000, centres lambda in {0.5, 0.9}       (seed tag 'hetero-confirm-l<lam>')
  * endpoint runs for the exploratory E1: 400 episodes at rho = 0 and rho = 1 with per-configuration refresh
    exactly as in coupled-harm-bo (seed tag 'hetero-confirm-endpoints')
Outputs results/confirm/records_<task>/<key>__l<lam>.npz and endpoints_<task>.json.
"""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
import os  # noqa: E402
BASE = Path(os.environ.get("HETEROBO_CONFIRM_DIR", ROOT / "results/confirm"))   # dry runs use another directory
sys.path.insert(0, str(ROOT))
from experiments.pilot.overlap_pilot import C, E, episode_records  # noqa: E402

PANEL_LABEL = {"classification": "C1", "regression": "C3"}
ARMS = ("transfer", "icm")
LAMS = (0.5, 0.9)
N_EPS, N_END, R = int(os.environ.get("HETEROBO_DRY_EPS", 3000)), int(os.environ.get("HETEROBO_DRY_END", 400)), 10


def endpoints(U_t, U_s, label, key):
    pol = E.Policies(U_s)
    f = U_t.mean(1)
    n = len(E.GRID)
    out = {a: {"0": [], "1": []} for a in ARMS}
    for m in range(N_END):
        rng = np.random.default_rng(C.seed_of("hetero-confirm-endpoints", label, key, m))
        prefix = rng.choice(n, C.PREFIX, replace=False)
        xi, fresh = rng.integers(0, R, n), rng.integers(0, R, n)
        ca = round(E.cost(pol.run("local", U_t[np.arange(n), xi], prefix), f), 7)
        for rho, eta in (("0", np.where(np.isin(np.arange(n), prefix), xi, fresh)), ("1", xi)):
            obs = U_t[np.arange(n), eta]
            for a in ARMS:
                cb = round(E.cost(pol.run(a, obs, prefix), f), 7)
                out[a][rho].append(int(cb - ca > C.DELTA))
    return {a: {r: float(np.mean(v)) for r, v in d.items()} for a, d in out.items()}


def job(args):
    task, key, src, tabdir, outdir = args
    U = {k: np.array(json.loads((tabdir / f"{k}.json").read_text())["U"]) for k in (key, src)}
    if np.ptp(U[key].mean(1)) == 0:
        return key, src, None, "excluded: constant objective"
    label = PANEL_LABEL[task]
    for lam in LAMS:
        path = outdir / f"{key}__l{lam}.npz"
        if path.exists():
            continue
        recs = episode_records(U[key], U[src], label, key, N_EPS, ARMS, f"hetero-confirm-l{lam}", lam)
        np.savez_compressed(path, lam=lam, source=src, **{f"{a}_{f}": np.array([r[f] for r in recs[a]], np.int8)
                                                         for a in ARMS for f in ("D", "shared", "coinc")})
    return key, src, endpoints(U[key], U[src], label, key), "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(PANEL_LABEL), required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    man = json.loads((BASE / f"manifest_{args.task}.json").read_text())
    meta = {d["key"]: d for d in man["datasets"]}
    pool = sorted(meta)
    tabdir = BASE / f"tables/{args.task}"
    outdir = BASE / f"records_{args.task}"
    outdir.mkdir(parents=True, exist_ok=True)
    corpus = args.task
    jobs = [(args.task, k, E.choose_source(k, pool, "nearest", PANEL_LABEL[args.task], corpus, meta), tabdir, outdir)
            for k in pool]
    res = {}
    with Pool(args.workers) as p:
        for key, src, endp, status in p.imap_unordered(job, jobs):
            res[key] = dict(source=src, endpoints=endp, status=status)
            print(key, src, status, endp, flush=True)
    (BASE / f"endpoints_{args.task}.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
