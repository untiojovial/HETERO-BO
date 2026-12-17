"""CONFIRMATORY: utility tables U[x, r] for the accepted datasets with the frozen coupled-harm-bo tables.one
(panel P1 = SVC / balanced accuracy for classification; panel P3 = SVR / clipped R^2 for regression)."""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import os  # noqa: E402
BASE = Path(os.environ.get("HETEROBO_CONFIRM_DIR", ROOT / "results/confirm"))   # dry runs use another directory
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import import_tables  # noqa: E402

T = import_tables()
PANEL = {"classification": "P1", "regression": "P3"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(PANEL), required=True)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    man = json.loads((BASE / f"manifest_{args.task}.json").read_text())
    out = BASE / f"tables/{args.task}"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(PANEL[args.task], d["key"], args.cache, out) for d in man["datasets"]]
    with Pool(args.workers) as p:
        for key, status in p.imap_unordered(T.one, jobs):
            print(key, status, flush=True)


if __name__ == "__main__":
    main()
