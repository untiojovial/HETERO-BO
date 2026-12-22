"""POST-HOC (D-C6), step 2: record-level overlap between the 180 confirmatory datasets and (a) the 319 datasets of
the development corpus, (b) each other.  Independent of dataset name, task, target and number of features.

For a pair (S = smaller, L = larger table):
  1. align columns one-to-one by the fraction of S-rows matched by equal values with multiplicity (histogram
     intersection / n_S >= 0.8), using only columns with >= 5 distinct values, best matches first;
  2. row match rate = fraction of a sample of S-rows whose tuple over the aligned columns occurs in L;
  3. null rate = the same after permuting every S-column independently (chance matches);
  4. OVERLAP if match >= 0.8, null <= 0.05 and the evidence uses >= 3 columns (or >= 5 aligned columns).  The
     thresholds were chosen after seeing the scores; every pair with match - null >= 0.2 is stored with its scores,
     and against the development corpus there is a gap between 0.85 (accepted) and 0.75 (rejected: shared zeros).
Limits (stated in DEVIATIONS.md): tables whose columns were recoded, rescaled or are all of low cardinality, and
different feature sets of the same objects, are not detectable this way; those are covered by the documented list
in overlap_audit.py.
"""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "results/confirm"
T, SUM = {}, {}


def summaries(H):
    out = []
    for j, c in enumerate(H):
        c = c[c != 0]
        u, k = np.unique(c, return_counts=True)
        if len(u) >= 5:
            out.append((j, u, k, H[j][np.random.default_rng(j).choice(H.shape[1], 32)]))
    return out


def inter(a, b):
    _, i, j = np.intersect1d(a[1], b[1], assume_unique=True, return_indices=True)
    return int(np.minimum(a[2][i], b[2][j]).sum())


def pair(ab):
    a, b = ab
    s, l = (a, b) if T[a].shape[1] <= T[b].shape[1] else (b, a)
    HS, HL = T[s], T[l]
    n = HS.shape[1]
    cand = []
    if len(SUM[s]) < 2 or len(SUM[l]) < 2:
        return None
    probe = np.array([x[3] for x in SUM[s]])           # speed filter: 32 random cells of every S-column
    for y in SUM[l]:
        i = np.minimum(np.searchsorted(y[1], probe), len(y[1]) - 1)
        for q in np.flatnonzero((y[1][i] == probe).sum(1) >= 17):   # a column with >= 80 % matched has ~26 of 32
            x = SUM[s][q]
            v = inter(x, y) / n
            if v >= 0.8:
                cand.append((v * np.log(len(x[1])), x[0], y[0]))
    cand.sort(reverse=True)
    us, ul, al = set(), set(), []
    for _, i, j in cand:
        if i not in us and j not in ul:
            us.add(i), ul.add(j), al.append((i, j))
    if len(al) < 2:
        return None
    rng = np.random.default_rng(0)
    rows = rng.choice(n, min(n, 2000), replace=False)
    best = None
    for k in sorted({2, 3, min(6, len(al)), len(al)}):
        if k > len(al):
            continue
        mult = rng.integers(1, 2**62, k) | 1
        with np.errstate(over="ignore"):
            big = set((HL[[j for _, j in al[:k]]] * mult[:, None]).sum(0).tolist())
            S = HS[[i for i, _ in al[:k]]][:, rows]
            real = (S * mult[:, None]).sum(0)
            null = (np.array([rng.permutation(c) for c in S]) * mult[:, None]).sum(0)
        m, z = np.mean([v in big for v in real.tolist()]), np.mean([v in big for v in null.tolist()])
        if best is None or m - z > best["match"] - best["null"]:
            best = dict(match=float(m), null=float(z), columns_used=k)
    return dict(a=a, b=b, aligned=len(al), rows=[int(T[a].shape[1]), int(T[b].shape[1])], **best)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cols", type=Path, required=True)
    ap.add_argument("--dev", type=Path, required=True, help="directory of the upstream corpus manifests")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    dev, conf, name = {}, {}, {}
    for t, f in (("classification", "corpus_manifest.json"), ("regression", "corpus_manifest_regression.json")):
        for d in json.loads((a.dev / f).read_text())["datasets"]:
            dev[d["key"]] = t
            name[d["key"]] = d["name"]
        for d in json.loads((BASE / f"manifest_{t}.json").read_text())["datasets"]:
            conf[d["key"]] = t
            name[d["key"]] = d["name"]
    missing = []
    for k in list(dev) + list(conf):
        f = a.cols / f"{k}.npz"
        if not f.exists():
            missing.append(k)
            continue
        T[k] = np.load(f)["H"]
        SUM[k] = summaries(T[k])
    ck, dk = sorted(k for k in conf if k in T), sorted(k for k in dev if k in T and k not in conf)
    jobs = [(c, d) for c in ck for d in dk] + [(c, e) for i, c in enumerate(ck) for e in ck[i + 1:]]
    with Pool(a.workers) as p:
        res = [r for r in p.imap_unordered(pair, jobs, chunksize=50) if r and r["match"] - r["null"] >= 0.2]
    for r in res:
        r.update(name_a=name[r["a"]], name_b=name[r["b"]], task_a=conf[r["a"]], task_b=dev.get(r["b"], conf.get(r["b"])),
                 kind="development" if r["b"] in dev else "within_confirmatory", overlap=r["match"] >= 0.8 and r["null"] <= 0.05 and (r["columns_used"] >= 3 or r["aligned"] >= 5))
    res.sort(key=lambda r: (r["kind"], -(r["match"] - r["null"]), r["a"], r["b"]))
    out = dict(note="POST-HOC record-level audit (deviation D-C6)", rule=__doc__.split("Limits")[0].strip().splitlines(),
               compared=dict(confirmatory=len(ck), development=len(dk), pairs=len(jobs)), not_loaded=missing, pairs=res)
    (BASE / "record_overlap.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["compared"], "missing", missing)
    for r in res:
        print("OVERLAP" if r["overlap"] else "weak   ", r["kind"][:6], r["a"], r["name_a"][:34], "~", r["b"], r["name_b"][:30], r["rows"],
              f"cols {r['aligned']} match {r['match']:.2f} null {r['null']:.2f}")


if __name__ == "__main__":
    main()
