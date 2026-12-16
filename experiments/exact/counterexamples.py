"""Exact counterexamples and checks of Phase 1-2 (all rational arithmetic).  Output: results/exact/counterexamples.json

 C1  Section 6 world vs control: mask tables, joint law of (C_A, C_B) identical for every scalar level.
 C2  The research prompt's reference script, run verbatim, agrees with the engine.
 C3  Prefix-free versions (no common random variable): R = 3 binary costs, and a version straddling 0.10.
 C4  Naive bound E[W^2] <= E_Q[v^M] is FALSE under adaptive overlap; E[W^2] <= v^d holds (tight).
 C5  Chronological vs spatial heterogeneity are different models (different suprema).
 C6  Crossing bound: the constant sqrt(2) is sharp (sequence of couplings), and the algebraic example of
     Section 5.2 violates it (p_0 = 0 but max = 1), hence is not realizable as a cost comparison.
 C7  Local minimax of the proposal: lambda* = 1/2, V* = 2/(1+pi) for several pi (exact), grid check.
 C8  MAX-CUT reductions (estimator, population) on random graphs.
"""

from __future__ import annotations

import itertools
import json
import random
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from heterobo.coupling import certified_max  # noqa: E402
from heterobo.hardness import cut_value, maxcut_estimator_instance, maxcut_world  # noqa: E402
from heterobo.branch_bound import evaluate, maximize  # noqa: E402
from heterobo.identifiability import control_world, heterogeneous_world, joint_cost_law  # noqa: E402
from heterobo.importance import overlap_distribution_target, proposal_moments  # noqa: E402
from heterobo.masks import diagonal_coefficients  # noqa: E402
from heterobo.moments import minimax_point, minimax_value_bruteforce, v0_mixture, v1_mixture, v_uniform  # noqa: E402
from heterobo.partial_bounds import independent_harm, makarov_upper  # noqa: E402
from heterobo.trajectories import random_world  # noqa: E402
from heterobo.worlds import Leaf, Read, TreePolicy, World, fixed_order, mask_risks, spatial_mask_risks, uniform_pmf  # noqa: E402


def s(x):
    return str(x)


def tab(d):
    return {"".join(map(str, k)): s(v) for k, v in d.items()}


def reference_script():
    """Verbatim reference code of Section 6 of the research prompt."""
    from fractions import Fraction
    from itertools import product

    def risk(mask, control=False):
        count = 0
        for u, x1, x2, z1, z2 in product(range(2), *[range(6)] * 4):
            x = (x1, x2)
            z = (z1, z2)
            y = tuple(a if keep else b for a, b, keep in zip(x, z, mask))
            cost_a = int(x[u] >= 3)
            index = 1 - u if control else u
            cost_b = int(y[index] == 3 * u)
            count += int(cost_b > cost_a)
        return Fraction(count, 2 * 6**4)

    return {m: (risk(m), risk(m, control=True)) for m in product([0, 1], repeat=2)}


def prefix_free(dilute: bool):
    """C_A = 1{X0 + X1 <= 2} (and 1 if X2 in {0,1,2} when diluted), C_B = 1{Y1 >= Y0}; R = 3 (X2: 5 values)."""
    pm = [uniform_pmf(3), uniform_pmf(3)] + ([uniform_pmf(5)] if dilute else [])
    a_coords = [0, 1, 2] if dilute else [0, 1]

    def ca(u, v):
        if dilute and v[2] <= 2:
            return 1
        return int(v[0] + v[1] <= 2)

    A = fixed_order(lambda u: a_coords, ca)
    B = fixed_order(lambda u: [0, 1], lambda u, v: int(v[1] >= v[0]))
    het = World(pm, {0: F(1)}, A, B, q=2, name="prefix-free" + (" diluted" if dilute else ""))
    # control: B reads private coordinates with P(C_B = 1) = 2/3
    pmc = pm + [uniform_pmf(3), uniform_pmf(3)]
    k = len(pm)
    Bc = fixed_order(lambda u: [k, k + 1], lambda u, v: int(v[k] >= 1))
    ctl = World(pmc, {0: F(1)}, A, Bc, q=2, name="prefix-free control")
    return het, ctl


def adaptive_sharing_world(R=3):
    """Shadowing: A and B run the same adaptive tree (read 0; then 1 if the value is 0, else 2).

    Under the target keep-first masks B's second query is always in S_A (M = 2); under the proposal it is
    shared only if (Y_0 = 0) == (X_0 = 0).  The tilted measure dQ~ = W^2/prod V dQ moves mass to M = 2.
    """
    tree = Read(0, {v: Read(1 if v == 0 else 2, {w: Leaf(w) for w in range(R)}) for v in range(R)})
    return World([uniform_pmf(R)] * 3, {0: F(1)}, TreePolicy({0: tree}), TreePolicy({0: tree}), q=2,
                 name="shadowing adaptive sharing")


def main():
    out = {}
    # C1
    H, C = heterogeneous_world(), control_world()
    rh, rc = mask_risks(H), mask_risks(C)
    same_law = all(joint_cost_law(H, r) == joint_cost_law(C, r) for r in (F(0), F(1, 5), F(1, 2), F(4, 5), F(1)))
    out["C1"] = dict(het=tab(rh), control=tab(rc), b_het=[s(x) for x in diagonal_coefficients(rh)],
                     b_control=[s(x) for x in diagonal_coefficients(rc)],
                     R_hom_het=s(certified_max(diagonal_coefficients(rh))[1]), R_het_het=s(max(rh.values())),
                     R_het_control=s(max(rc.values())), joint_law_identical_at_5_levels=same_law,
                     note="joint law is a polynomial of degree <= 2 in rho; equality at 5 points proves identity")
    # C2
    ref = reference_script()
    out["C2"] = dict(agree=all(ref[m] == (rh[m], rc[m]) for m in ref), reference={"".join(map(str, m)): [s(a), s(b)] for m, (a, b) in ref.items()})
    # C3
    res = {}
    for dil in (False, True):
        het, ctl = prefix_free(dil)
        ah, ac = mask_risks(het), mask_risks(ctl)
        res["diluted" if dil else "basic"] = dict(
            het=tab(ah), control=tab(ac), b_het=[s(x) for x in diagonal_coefficients(ah)],
            b_control=[s(x) for x in diagonal_coefficients(ac)],
            joint_law_identical=all(joint_cost_law(het, r) == joint_cost_law(ctl, r) for r in (F(0), F(1, 3), F(1, 2), F(2, 3), F(1))),
            R_het=s(max(ah.values())), R_het_control=s(max(ac.values())))
    out["C3"] = res
    # C4
    w = adaptive_sharing_world()
    mom = proposal_moments(w, F(1, 2))
    v = v_uniform(3)
    c4 = {}
    for m, mm in mom.items():
        # E_Q[v^M]: overlap law under the proposal
        from heterobo.importance import proposal_paths
        evm = sum(p.prob * v ** len(p.shared) for p in proposal_paths(w, F(1, 2)))
        c4["".join(map(str, m))] = dict(E_W2=s(mm.second_w), E_Q_vM=s(evm), v_d=s(v**2),
                                        naive_bound_violated=mm.second_w > evm,
                                        overlap_law_target={k: s(x) for k, x in overlap_distribution_target(w, m).items()})
    out["C4"] = c4
    # C5
    found = None
    for seed in range(400):
        rw = random_world(seed, N=3, R=2, depth_a=2, depth_b=3, overlap="full")
        rw.q = 3
        ac, asp = mask_risks(rw), spatial_mask_risks(rw)
        if max(ac.values()) != max(asp.values()):
            found = dict(seed=seed, chrono_max=s(max(ac.values())), spatial_max=s(max(asp.values())),
                         chrono_diag=[s(x) for x in diagonal_coefficients(ac)],
                         spatial_diag=[s(x) for x in diagonal_coefficients(asp)],
                         same_diagonal_endpoints=(ac[(0, 0, 0)] == asp[(0, 0, 0)] and ac[(1, 1, 1)] == asp[(1, 1, 1)]))
            break
    out["C5"] = found
    # C6
    seq = []
    for n in (1, 2, 4, 16, 64, 256):
        for p in (F(1, 10), F(1, 2), F(1)):
            L = F(10**6)
            fa = {F(i): p / n for i in range(1, n + 1)}
            fa[L] = fa.get(L, F(0)) + (1 - p)
            fb = {F(i) + F(1, 2): p / n for i in range(1, n + 1)}
            fb[-L] = fb.get(-L, F(0)) + (1 - p)
            fa = {k: x for k, x in fa.items() if x}
            fb = {k: x for k, x in fb.items() if x}
            p0 = independent_harm(fa, fb, F(0))
            seq.append(dict(n=n, p=s(p), p0=s(p0), makarov=s(makarov_upper(fa, fb, F(0))),
                            ratio_to_sqrt2p0=float(makarov_upper(fa, fb, F(0))) / min(1, float(2 * p0) ** 0.5)))
    out["C6"] = dict(sharpness_sequence=seq,
                     algebraic_example="H = prod_{i<=4} rho_i prod_{i>4}(1-rho_i): p0 = H(0) = 0 but max H = 1 > sqrt(2*0)")
    # C7
    c7 = []
    for pi in (F(0), F(1, 10), F(1, 3), F(1, 2), F(9, 10)):
        p, lam, V = minimax_point(pi)
        bf = minimax_value_bruteforce(pi)
        c7.append(dict(pi=s(pi), p_star=s(p), lambda_star=s(lam), V_star=s(V),
                       V0_at_half=s(v0_mixture(F(1, 2), pi)), V1_at_half=s(v1_mixture(F(1, 2), pi)),
                       grid_argmin_p=bf[0], grid_value=bf[1]))
    out["C7"] = dict(points=c7, v_R={R: s(v_uniform(R)) for R in (2, 3, 5, 10, 20)})
    # C8
    rng = random.Random(7)
    c8 = []
    for _ in range(6):
        n = rng.randint(3, 6)
        edges = [e for e in itertools.combinations(range(n), 2) if rng.random() < 0.5] or [(0, 1)]
        world, const, kappa = maxcut_world(n, edges)
        a = mask_risks(world)
        c, W0, W1, cst, kp = maxcut_estimator_instance(n, edges)
        bb = maximize(c, W0, W1)
        mc = max(cut_value(edges, m) for m in itertools.product((0, 1), repeat=n))
        c8.append(dict(n=n, edges=edges, population_identity=all(a[m] == const + kappa * cut_value(edges, m) for m in a),
                       estimator_identity=all(abs(evaluate(c, W0, W1, m) - (cst + kp * cut_value(edges, m))) < 1e-12
                                              for m in itertools.product((0, 1), repeat=n)),
                       maxcut=mc, R_het=s(max(a.values())), bb_recovers_maxcut=abs(bb.lower - (cst + kp * mc)) < 1e-12))
    out["C8"] = c8
    (ROOT / "results/exact/counterexamples.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:6000])


if __name__ == "__main__":
    main()
