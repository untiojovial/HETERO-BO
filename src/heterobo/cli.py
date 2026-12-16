"""Command line: certify heterogeneous harm from episode records.

    heterobo-certify records.npz --prefix transfer --R 10 --gamma 0.05

``records.npz`` holds ``<prefix>_D`` (n,), ``<prefix>_shared`` (n, q) and ``<prefix>_coinc`` (n, q) as produced
by experiments/pilot/overlap_pilot.py (uniform marginals on R values, proposal lambda = 1/2), or ``D``, ``W0``,
``W1`` arrays directly (any marginals).  Prints a JSON report with the global and local certificates.
"""

from __future__ import annotations

import argparse
import json
import sys

import numpy as np

from .certificates import Records, box_certificate, global_certificate, kappa


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="heterobo-certify")
    ap.add_argument("records")
    ap.add_argument("--prefix", default="")
    ap.add_argument("--R", type=int, help="uniform marginals on R values (coincidence records)")
    ap.add_argument("--pi-min", type=float, help="smallest reference mass (for W0/W1 records)")
    ap.add_argument("--gamma", type=float, default=0.05)
    ap.add_argument("--depths", type=int, nargs="+")
    ap.add_argument("--etas", type=float, nargs="+", default=[0.05, 0.1, 0.15, 0.2])
    args = ap.parse_args(argv)
    z = np.load(args.records)
    pre = f"{args.prefix}_" if args.prefix else ""
    if f"{pre}coinc" in z:
        if args.R is None:
            ap.error("--R is required for coincidence records")
        rec = Records.from_coincidences(z[f"{pre}D"], z[f"{pre}shared"], z[f"{pre}coinc"], args.R)
        pi_min = 1 / args.R
    else:
        if args.pi_min is None:
            ap.error("--pi-min is required for W0/W1 records")
        rec = Records(z[f"{pre}D"], z[f"{pre}W0"], z[f"{pre}W1"], float(z.get(f"{pre}lam", 0.5)))
        pi_min = args.pi_min
    v = 2 / (1 + pi_min)
    depths = args.depths or sorted({1, max(1, rec.q // 2), rec.q})
    g = global_certificate(rec, args.gamma, depths, v)
    b = box_certificate(rec, args.gamma, args.etas, kappa(pi_min, rec.lam), pi_min)
    report = dict(n=rec.n, q=rec.q, gamma=args.gamma, global_certificate=g.value, global_details=g.details,
                  box=b, note="global and box certificates are valid upper bounds (prob >= 1 - gamma each); "
                              "[L, U] intervals hold with prob >= 1 - 2 gamma")
    json.dump(report, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
