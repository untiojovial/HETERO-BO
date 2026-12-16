"""EXPLORATORY validation with the real frozen policies: overlap IS estimates vs direct Monte Carlo.

For 3 pilot datasets (P1, 'nearest', transfer mixture) and 4 chronological masks, the mask risk a_m is
estimated (i) directly, running B with the mask through the frozen phase-5 chronological runner of
coupled-harm-bo (3,000 fresh paired base worlds, independent seeds), and (ii) by reweighting the 3,000
overlap-proposal episodes of results/pilot/records (Theorem 5).  Both estimators are unbiased for the same a_m,
so z = (direct - IS) / sqrt(se_d^2 + se_IS^2) should look standard normal.  Output: results/pilot/unbiasedness_real.json
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import import_phase5_runner, import_study, upstream_root  # noqa: E402

C, E = import_study()
Runner = import_phase5_runner()
R, Q, N_EPS = 10, 11, 3000
DATASETS = ("openml-1111", "openml-23", "pmlb-ionosphere")
MASKS = {"all_refresh": (0,) * Q, "all_keep": (1,) * Q, "alternating": tuple(t % 2 for t in range(Q)),
         "first_half_keep": tuple(int(t < 6) for t in range(Q))}
# heterogeneous coin vectors near 1/2: bounded weights (light tails), so the z-test is meaningful
RHOS = {"rho_alt_.4_.6": tuple(0.4 if t % 2 else 0.6 for t in range(Q)), "rho_all_.6": (0.6,) * Q,
        "rho_all_.4": (0.4,) * Q, "rho_half_.65_.35": tuple(0.65 if t < 6 else 0.35 for t in range(Q))}


def direct(args):
    k, src = args
    root = upstream_root()
    U = {x: np.array(json.loads((root / f"coupling_paper/results/confirmatory/tables/P1/{x}.json").read_text())["U"])
         for x in (k, src)}
    run = Runner(U[k], U[src])
    n = run.N
    D = {name: [] for name in list(MASKS) + list(RHOS)}
    for i in range(N_EPS):
        rng = np.random.default_rng(C.seed_of("hetero-direct", "P1", k, i))
        prefix = rng.choice(n, C.PREFIX, replace=False)
        xi, fresh = rng.integers(0, R, n), rng.integers(0, R, n)
        za, zf = run.z(xi), run.z(fresh)
        ca = round(run.cost(E.Policies.run(run.P, "local", run.U[run.ar, xi], prefix)), 7)
        st = run.state("transfer", prefix, za)
        for name, m in MASKS.items():
            traj = run.continue_run(st, prefix, lambda s, j, m=m: za[j] if (s < Q and m[s]) else zf[j])
            D[name].append(int(round(run.cost(traj), 7) - ca > C.DELTA))
        coins = rng.random(Q)                       # chronological heterogeneous coins (common uniforms)
        for name, rho in RHOS.items():
            keep = coins < np.array(rho)
            traj = run.continue_run(st, prefix, lambda s, j, keep=keep: za[j] if (s < Q and keep[s]) else zf[j])
            D.setdefault(name, []).append(int(round(run.cost(traj), 7) - ca > C.DELTA))
    return k, {name: (float(np.mean(v)), float(np.std(v, ddof=1) / math.sqrt(N_EPS))) for name, v in D.items()}


def overlap_is(k):
    z = np.load(ROOT / f"results/pilot/records/{k}.npz")
    D, S, Cc = z["transfer_D"].astype(float), z["transfer_shared"], z["transfer_coinc"]
    w0 = np.where(S == 1, np.where(Cc == 1, 2 / (R + 1), 2.0), 1.0)
    w1 = np.where(S == 1, np.where(Cc == 1, 2 * R / (R + 1), 0.0), 1.0)
    out = {}
    for name, m in MASKS.items():
        x = D * np.where(np.array(m)[None, :] == 1, w1, w0).prod(1)
        out[name] = (float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x))))
    for name, rho in RHOS.items():
        r = np.array(rho)[None, :]
        x = D * (r * w1 + (1 - r) * w0).prod(1)
        out[name] = (float(x.mean()), float(x.std(ddof=1) / math.sqrt(len(x))))
    return out


def main():
    root = upstream_root()
    an = json.loads((root / "coupling_paper/results/confirmatory/analysis_P1.json").read_text())
    src = {x["target"]: x["source"] for x in an["datasets"] if x["regime"] == "nearest"}
    with Pool(3) as p:
        dres = dict(p.map(direct, [(k, src[k]) for k in DATASETS]))
    rows, zs = [], []
    for k in DATASETS:
        isr = overlap_is(k)
        for name in list(MASKS) + list(RHOS):
            (md, sd), (mi, si) = dres[k][name], isr[name]
            zval = (md - mi) / math.sqrt(sd**2 + si**2) if sd + si > 0 else 0.0
            zs.append(zval)
            rows.append(dict(dataset=k, mask=name, kind="vertex" if name in MASKS else "box_near_half",
                             direct=md, se_direct=sd, overlap_is=mi, se_is=si, z=zval,
                             se_ratio=si / sd if sd > 0 else None))
    zb = [r["z"] for r in rows if r["kind"] == "box_near_half"]
    zv = [r["z"] for r in rows if r["kind"] == "vertex"]
    out = dict(note="EXPLORATORY; development data. Vertex masks have heavy-tailed weights (up to 1.82^M): their "
                    "empirical standard errors are unreliable and the z-values are not a valid test. Box vectors "
                    "near 1/2 have bounded weights and give a valid test.", n_episodes=N_EPS, rows=rows,
               box_max_abs_z=max(abs(z) for z in zb), box_chi2=sum(z * z for z in zb), box_df=len(zb),
               vertex_max_abs_z=max(abs(z) for z in zv), vertex_all_positive=all(z >= 0 for z in zv))
    zs = zb
    (ROOT / "results/pilot/unbiasedness_real.json").write_text(json.dumps(out, indent=1))
    for r in rows:
        print(r["dataset"], r["mask"], round(r["direct"], 4), "+-", round(r["se_direct"], 4), "| IS",
              round(r["overlap_is"], 4), "+-", round(r["se_is"], 4), "| z", round(r["z"], 2))
    print("box: max|z|", round(out["box_max_abs_z"], 2), "chi2", round(out["box_chi2"], 2), "df", out["box_df"])


if __name__ == "__main__":
    main()
