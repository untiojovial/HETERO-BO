"""POST-HOC (D-C6), step 1: load the RAW tables of the 319 development and 180 confirmatory datasets and store one
hashed-column file per dataset for record_overlap.py.  Each dataset is read in its own process (native crashes and
hangs are recorded, not fatal).  Uses the unmodified upstream loader through the adapter."""
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import import_corpus, upstream_root  # noqa: E402


def entries():
    up = upstream_root() / "coupling_paper/phase2/results"
    out = {}
    for f in (up / "corpus_manifest.json", up / "corpus_manifest_regression.json",
              ROOT / "results/confirm/manifest_classification.json", ROOT / "results/confirm/manifest_regression.json"):
        for d in json.loads(f.read_text())["datasets"]:
            out[d["key"]] = d
    return out


def to_float(v):
    """Plain float(); pandas.to_numeric crashes natively on some strings (e.g. hashes that look like 1e99...)."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def one(key, cache, out):
    """Every cell -> 64-bit hash of its canonical value (numbers rounded to 6 significant digits; text lower-cased)."""
    import numpy as np
    import pandas as pd
    C = import_corpus()
    r = entries()[key]
    if r["source"] == "openml":
        _, df, _ = C.load_openml(r, cache)
    else:
        raw = cache / f"pmlb-{r['name']}.tsv.gz"
        if not raw.exists():
            raw.write_bytes(C.get(C.PMLB_DATA.format(r["name"]), binary=True))
        df = pd.read_csv(gzip.open(raw), sep="\t")
    cols, names = [], []
    for c in df.columns:
        s = df[c]
        num = s.astype(float) if s.dtype.kind in "fiub" else s.astype(object).map(to_float)
        if num.notna().sum() >= 0.9 * max(1, s.notna().sum()):
            txt = num.map(lambda v: "" if v != v else f"{v:.6g}")
        else:
            txt = s.astype(object).map(lambda v: "" if v is None or v != v else str(v).strip().lower())
        u, inv = np.unique(txt.to_numpy(dtype=str), return_inverse=True)
        h = np.array([0 if t == "" else int.from_bytes(hashlib.blake2b(t.encode(), digest_size=8).digest(), "little") >> 1
                      for t in u], np.int64)
        cols.append(h[inv])
        names.append(str(c))
    np.savez_compressed(out / f"{key}.npz", H=np.array(cols, np.int64), names=np.array(names))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--key")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.key:
        return one(a.key, a.cache, a.out)

    def run(k):
        if (a.out / f"{k}.npz").exists():
            return k, "ok"
        try:
            p = subprocess.run([sys.executable, __file__, "--cache", a.cache, "--out", a.out, "--key", k],
                               capture_output=True, text=True, timeout=900)
            return k, "ok" if p.returncode == 0 else f"exit {p.returncode}: {p.stderr.strip()[-150:]}"
        except subprocess.TimeoutExpired:
            return k, "timeout"
    with ThreadPoolExecutor(a.workers) as ex:
        for k, s in ex.map(run, entries()):
            print(k, s, flush=True)


if __name__ == "__main__":
    main()
