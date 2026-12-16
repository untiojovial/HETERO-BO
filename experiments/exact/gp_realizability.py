"""Study A/B pilot: does the scalar/heterogeneous gap occur with the archived GP-EI and transfer policies?

Exact enumeration (no Monte Carlo) on small hyperparameter-optimization-like worlds:

* catalogue of N configurations on a 1-D grid; utility table U[x, r], r in {0..R-1} (split index);
* world xi_x ~ U{0..R-1} iid; observing x returns U[x, xi_x]; latent objective f(x) = mean_r U[x, r];
* common prefix: configuration 0, its split index u ~ U{0..R-1} is the common information U;
* A = archived local GP-EI (AdaptiveTransfer without sources); B = archived prequential transfer mixture
  (AdaptiveTransfer with one source, floor 0.1, k = 1), same standardization rules as Coupled-Harm-BO;
* budget T = 1 + q + 1; cost = mean simple regret of f over the post-prefix queries (as in the original);
  q = T - p - 1 influential revelations (checked exactly with ``check_q``).

For every instance we compute all 2^q mask risks a_m exactly, R_het = max a_m, and R_hom = max of the
Bernstein curve by certified subdivision.  The policies are imported read-only from the pinned upstream
snapshot (hash-verified).  Output: results/exact/gp_realizability.json.

This is an existence check inside a restricted family; it is NOT evidence about the frequency of the
phenomenon in the original HPO corpus (that requires Study D).
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from heterobo.coupling import certified_max  # noqa: E402
from heterobo.masks import diagonal_coefficients  # noqa: E402
from heterobo.worlds import FunctionPolicy, World, check_q, mask_risks, uniform_pmf  # noqa: E402
from reference.adapters.upstream import import_reference  # noqa: E402

AdaptiveTransfer, Source, _ = import_reference()


def make_policy(U, grid, source_y, kind, budget, length_scale=0.25, floor=0.1):
    R = U.shape[1]
    f_src = source_y
    mu, sd = float(f_src.mean()), float(max(f_src.std(), 1e-3))
    noise = float(max(1e-4, (np.median(np.abs(U - U.mean(1, keepdims=True)).max(1)) / sd) ** 2))
    kw = dict(target_time=1.0, dimension=1, length_scale=length_scale, noise_variance=noise, k=1, floor=floor)
    src = Source("source", np.array([0.0]), grid, (f_src - mu) / sd, 0.0)
    proto = AdaptiveTransfer([0.0], [src] if kind == "transfer" else [], **kw)
    f = U.mean(1)
    cache: dict = {}

    def selections(u, hist):
        key = (u, hist)
        if key in cache:
            return cache[key]
        model = copy.deepcopy(proto)
        model.observe(grid[0], (U[0, u] - mu) / sd)
        chosen = [0]
        for j, v in hist:
            model.observe(grid[j], (U[j, v] - mu) / sd)
            chosen.append(j)
        if len(chosen) >= budget:
            cache[key] = None
            return None
        a = model.acquisition(grid)
        a[chosen] = -np.inf
        cache[key] = int(np.argmax(a))
        return cache[key]

    def cost(u, hist):
        idx = [0] + [j for j, _ in hist]
        regret = np.minimum.accumulate(f.max() - f[np.asarray(idx)])
        return Fraction(round(float(regret[1:].mean()), 9)).limit_denominator(10**9)

    return FunctionPolicy(selections, cost)


def instance(seed, N=6, R=3, q=2, kind="transfer", delta=Fraction(0)):
    rng = np.random.default_rng(seed)
    grid = np.linspace(0, 1, N)[:, None]
    base = np.sin(2 * np.pi * (grid[:, 0] * rng.uniform(0.5, 1.5) + rng.uniform()))
    U = base[:, None] + rng.normal(0, rng.uniform(0.2, 1.0), size=(N, R))
    source = base + rng.normal(0, rng.uniform(0.1, 1.0), size=N)
    budget = 1 + q + 1
    A = make_policy(U, grid, source, "local", budget)
    B = make_policy(U, grid, source, kind, budget)
    return World([uniform_pmf(R)] * N, uniform_pmf(R), A, B, q=q, delta=delta, name=f"gp-{kind}-{seed}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--q", type=int, default=2)
    ap.add_argument("--R", type=int, default=3)
    ap.add_argument("--N", type=int, default=6)
    ap.add_argument("--alpha", type=float, default=0.10)
    ap.add_argument("--out", type=Path, default=ROOT / "results/exact/gp_realizability.json")
    args = ap.parse_args()
    alpha = Fraction(args.alpha).limit_denominator(1000)
    rows = []
    for seed in range(args.seeds):
        w = instance(seed, N=args.N, R=args.R, q=args.q)
        if seed < 10:
            assert check_q(w), "q is not the number of influential revelations"
        a = mask_risks(w)
        b = diagonal_coefficients(a)
        lo, hi, arg = certified_max(b, Fraction(1, 10**12))
        rhet = max(a.values())
        worst = max(a, key=lambda m: a[m])
        rows.append(dict(seed=seed, a={"".join(map(str, m)): str(v) for m, v in a.items()},
                         R_hom_lo=str(lo), R_hom_hi=str(hi), R_het=str(rhet), worst_mask="".join(map(str, worst)),
                         gap=float(rhet - hi), flip=bool(hi <= alpha < rhet)))
    gaps = [r["gap"] for r in rows]
    summary = dict(seeds=args.seeds, q=args.q, R=args.R, N=args.N, alpha=str(alpha),
                   fraction_positive_gap=float(np.mean([g > 1e-12 for g in gaps])),
                   max_gap=max(gaps), flips=sum(r["flip"] for r in rows),
                   flip_seeds=[r["seed"] for r in rows if r["flip"]])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(dict(summary=summary, rows=rows), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
