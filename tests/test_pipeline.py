"""Phase 5 — the certification pipeline matches exact enumeration and the earlier analyses."""
import json
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from heterobo.certificates import Records, box_certificate, global_certificate, kappa_uniform, maximize
from heterobo.masks import all_masks
from heterobo.simulate import path_table, simulate
from heterobo.trajectories import random_world
from heterobo.worlds import mask_risks

ROOT = Path(__file__).resolve().parents[1]


def test_path_table_reproduces_exact_mask_risks():
    for seed in range(10):
        w = random_world(seed, N=4, R=2, depth_a=2, depth_b=3, n_u=2, uniform=seed % 2 == 0, overlap="mixed")
        a = mask_risks(w)
        t = path_table(w)
        for m in all_masks(w.q):
            wm = np.where(np.array(m)[None, :] == 1, t.W1, t.W0).prod(1)
            assert abs(float((t.prob * t.D * wm).sum()) - float(a[m])) < 1e-12


def test_live_sampler_matches_path_law():
    w = random_world(11, N=4, R=2, depth_a=2, depth_b=3, n_u=2, uniform=False, overlap="mixed")
    a = mask_risks(w)
    rec = simulate(w, 20000, np.random.default_rng(0))
    for m in all_masks(w.q):
        x = rec.D * np.where(np.array(m)[None, :] == 1, rec.W1, rec.W0).prod(1)
        se = x.std(ddof=1) / np.sqrt(len(x))
        assert abs(x.mean() - float(a[m])) < 5 * se + 1e-9


def test_maximize_dispatch_exact():
    rng = np.random.default_rng(1)
    for _ in range(30):
        n, q = 40, rng.integers(2, 9)
        W0 = rng.choice([2 / 11, 2.0, 1.0], size=(n, q))
        W1 = np.where(W0 == 1.0, 1.0, np.where(W0 == 2.0, 0.0, 20 / 11))
        c = rng.random(n) / n
        r = maximize(c, W0, W1)
        brute = max(float(c @ np.where(np.array(m)[None, :] == 1, W1, W0).prod(1)) for m in all_masks(int(q)))
        assert r.lower <= brute + 1e-12 <= r.upper + 2e-12 and abs(r.lower - brute) < 1e-9


def test_library_reproduces_pilot_analysis():
    """Regression: the library gives the certificates of results/pilot/pilot_analysis.json."""
    ref = json.loads((ROOT / "results/pilot/pilot_analysis.json").read_text())["per_dataset"]
    k = "openml-1111"
    z = np.load(ROOT / f"results/pilot/records/{k}.npz")
    rec = Records.from_coincidences(z["transfer_D"], z["transfer_shared"], z["transfer_coinc"], 10)
    g = global_certificate(rec, 0.05, (3, 5, 7, 9, 11), 20 / 11)
    assert abs(g.value - ref[k]["transfer"]["global_best"]) < 1e-9
    b = box_certificate(rec, 0.05, (0.05, 0.1, 0.15, 0.2, 0.25), kappa_uniform(10), 0.1)
    for eta, v in ref[k]["transfer"]["local_box"].items():
        assert abs(b[eta]["U"] - v["cert"]) < 1e-9


def test_cli_runs(capsys):
    from heterobo.cli import main
    assert main([str(ROOT / "results/pilot/records/openml-1111.npz"), "--prefix", "transfer", "--R", "10"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert 0 <= out["global_certificate"] <= 1 and out["q"] == 11
