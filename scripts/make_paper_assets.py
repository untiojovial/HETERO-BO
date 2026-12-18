"""Build the figures (paper/figures/*.pdf) and LaTeX tables (paper/generated/*.tex) of the manuscript from
the committed result files. Deterministic; reads only results/ and the exact engine. Run:
    .venv/bin/python scripts/make_paper_assets.py
"""
import json
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG, GEN = ROOT / "paper/figures", ROOT / "paper/generated"
CONF = ROOT / "results/confirm"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]       # validated categorical slots 1-4 (light)
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "font.family": "serif"})
ETAS = ["0.05", "0.1", "0.15", "0.2", "0.25"]


def fmt(x, nd=3):
    return f"{x:.{nd}f}"


def sci(p):
    m, e = f"{p:.1e}".split("e")
    return f"${m}\\times10^{{{int(e)}}}$"


def fig_nonidentifiability():
    """Section-6 pair: H_het(rho1, rho2) = 1/12 + (rho1 - rho2)/24 versus the control world H = 1/12.
    Both worlds have the same scalar joint cost law for every rho (exact, results/exact/counterexamples.json)."""
    g = np.linspace(0, 1, 201)
    R1, R2 = np.meshgrid(g, g)
    H = 1 / 12 + (R1 - R2) / 24
    fig, ax = plt.subplots(1, 2, figsize=(6.3, 2.6), gridspec_kw=dict(width_ratios=[1.05, 1]))
    im = ax[0].imshow(H, origin="lower", extent=(0, 1, 0, 1), cmap="Blues", vmin=0, vmax=0.13, aspect="equal")
    cs = ax[0].contour(R1, R2, H, levels=[0.10], colors=[INK], linewidths=1.0)
    ax[0].text(0.66, 0.10, r"$H=\alpha=0.10$", fontsize=8, color="white", rotation=38)
    ax[0].plot([0, 1], [0, 1], color=SERIES[1], lw=2)
    ax[0].annotate("scalar couplings\n(diagonal)", xy=(0.62, 0.62), xytext=(0.05, 0.80), fontsize=8, color=INK,
                   arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax[0].set_xlabel(r"$\rho_1$")
    ax[0].set_ylabel(r"$\rho_2$")
    ax[0].set_title("World 1: $H(\\rho_1,\\rho_2)$", fontsize=9, color=INK)
    cb = fig.colorbar(im, ax=ax[0], fraction=0.046, pad=0.04)
    cb.ax.tick_params(labelsize=7)
    rho = np.linspace(0, 1, 101)
    ax[1].plot(rho, np.full_like(rho, 1 / 12), color=SERIES[1], lw=2)
    ax[1].text(0.02, 1 / 12 - 0.013, "scalar curve $h(\\rho)=1/12$ (both worlds)\nWorld 2: $\\sup H = 1/12$", fontsize=8,
               color=INK, va="top")
    ax[1].axhline(1 / 8, color=SERIES[0], lw=2)
    ax[1].text(0.02, 1 / 8 + 0.004, "World 1: $\\sup H = 1/8$", fontsize=8, color=INK)
    ax[1].axhline(0.10, color=INK2, lw=0.8, ls="--")
    ax[1].text(0.70, 0.102, r"$\alpha=0.10$", fontsize=8, color=INK2)
    ax[1].set_ylim(0, 0.15)
    ax[1].set_xlabel(r"scalar level $\rho$")
    ax[1].set_ylabel("harm probability")
    ax[1].grid(axis="y", color=GRID, lw=0.6)
    fig.tight_layout()
    fig.savefig(FIG / "nonidentifiability.pdf")
    plt.close(fig)


def fig_confirm(A):
    rows = A["rows"]
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    combos = [("classification", "transfer", "Classification, transfer (H3$'$)"),
              ("classification", "icm", "Classification, ICM (H5a)"),
              ("regression", "transfer", "Regression, transfer (H5b)"),
              ("regression", "icm", "Regression, ICM (descr.)")]
    x = [float(e) for e in ETAS]
    for c, (task, arm, lab) in enumerate(combos):
        S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == 0.5 and r["ucb"] <= 0.10]
        y = [sum(r["U"][e] <= 0.10 for r in S) / len(S) for e in ETAS]
        ax.plot(x, y, color=SERIES[c], lw=2, marker="o", ms=4, label=f"{lab}, $N={len(S)}$")
    ax.axhline(0.6, color=INK2, lw=0.8, ls="--")
    ax.text(0.052, 0.62, "$p_0=0.6$", fontsize=8, color=INK2)
    ax.axvline(0.10, color=GRID, lw=1)
    ax.set_xlabel(r"box half-width $\eta$ around $\rho=\frac{1}{2}\mathbf{1}$ ($q=11$ coordinates)")
    ax.set_ylabel("certified robust / scalar-safe")
    ax.set_ylim(-0.02, 1.02)
    ax.set_xticks(x)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "confirm_robustness.pdf")
    plt.close(fig)


def tab_hypotheses(A):
    H = A["hypotheses"]
    lines = [r"\begin{tabular}{llrrrrl}", r"\toprule",
             r"Hypothesis & Panel / arm & Robust / safe & Proportion & $p$ & $p_{\rm Holm}$ & Outcome\\", r"\midrule"]
    lab = {"H3'": ("H3$'$ (primary)", "classification, transfer"), "H5a": ("H5a", "classification, ICM"),
           "H5b": ("H5b", "regression, transfer")}
    for h, d in H.items():
        lines.append(f"{lab[h][0]} & {lab[h][1]} & {d['robust']} / {d['n_scalar_safe']} & {fmt(d['proportion'])} & "
                     f"{sci(d['p'])} & {sci(d['p_holm'])} & {'supported' if d['supported'] else 'not supported'}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_hypotheses.tex").write_text("\n".join(lines) + "\n")
    H2 = A["H2_descriptive"]
    (GEN / "h2.tex").write_text(f"\\newcommand{{\\HtwoK}}{{{H2['certified_flips']}}}\\newcommand{{\\HtwoN}}{{{H2['combinations']}}}"
                                f"\\newcommand{{\\HtwoHi}}{{{H2['ci95'][1]:.4f}}}\n")


def tab_descriptive(Dd):
    S = Dd["summary"]
    lines = [r"\begin{tabular}{lrrrrrrr}", r"\toprule",
             r"Panel, arm, centre & safe / unsafe & \multicolumn{4}{c}{robust among safe at $\eta=$} & inconcl. & global\\",
             r" & (of 90) & 0.05 & 0.10 & 0.15 & 0.20 & at 0.10 & cert.\\", r"\midrule"]
    for k, v in S.items():
        task, arm, c = k.split(":")
        name = f"{'Class.' if task == 'classification' else 'Regr.'}, {'transfer' if arm == 'transfer' else 'ICM'}, {c[2:]}"
        rb = v["robust_given_scalar_safe"]
        g = v.get("global_certified_safe")
        lines.append(f"{name} & {v['scalar_safe']} / {v['scalar_unsafe']} & {rb['0.05']} & {rb['0.1']} & {rb['0.15']} & "
                     f"{rb['0.2']} & {v['inconclusive_010']} & {'--' if g is None else g}\\\\")
    # data-independent floor: the certificate's value when no harm is observed (D = 0 in every episode)
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from heterobo.certificates import Records, box_certificate, kappa
    lines.append(r"\midrule")
    for c in (0.5, 0.9):
        rec = Records.from_coincidences(np.zeros(3000), np.ones((3000, 11), bool), np.ones((3000, 11), bool), 10, c)
        fl = box_certificate(rec, 0.05, [float(e) for e in ETAS], kappa(0.1, c), 0.1, pis=[0.1])
        lines.append(f"Floor of $U(\\eta)$, centre {c} & & " + " & ".join(f"{fl[e]['U']:.3f}" for e in ETAS[:4])
                     + f" & \\multicolumn{{2}}{{l}}{{($\\eta=0.25$: {fl['0.25']['U']:.3f})}}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_descriptive.tex").write_text("\n".join(lines) + "\n")


def tab_e1(A):
    lines = [r"\begin{tabular}{lrrr}", r"\toprule",
             r"Panel, arm & endpoint flip: robust / total & no flip: robust / total & Fisher $p$ (one-sided)\\", r"\midrule"]
    for k, v in A["E1_exploratory"].items():
        task, arm = k.split(":")
        p = v["fisher_p"]
        lines.append(f"{'Class.' if task == 'classification' else 'Regr.'}, {'transfer' if arm == 'transfer' else 'ICM'} & "
                     f"{v['flip_robust']} / {v['flip_robust'] + v['flip_not']} & {v['noflip_robust']} / {v['noflip_robust'] + v['noflip_not']} & "
                     f"{'--' if p is None else f'{p:.2g}'}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_e1.tex").write_text("\n".join(lines) + "\n")


def tab_selection():
    out = {}
    for t in ("classification", "regression"):
        m = json.loads((CONF / f"manifest_{t}.json").read_text())
        dec = m["decisions"]
        acc = {d["key"] for d in dec if d["accepted"]}
        reason = [d["reason"] or "" for d in dec]
        dup = [r.split(" of ")[1] for r in reason if r.startswith("duplicate")]
        out[t] = dict(listed=m["counts"]["listed"], meta=m["counts"]["meta_eligible"],
                      excl=m["counts"]["after_chb_and_name_exclusions"], onev=m["counts"]["one_version_per_name"],
                      examined=len(dec), accepted=len(acc), dup_acc=sum(k in acc for k in dup),
                      dup_other=sum(k not in acc for k in dup),
                      target=sum(r.startswith("excluded") for r in reason), error=sum(r.startswith("error") for r in reason))
    c, r = out["classification"], out["regression"]
    rows = [("Active OpenML datasets listed", "listed"), ("Eligible by metadata", "meta"),
            ("After excluding the development corpus and derived names", "excl"), ("One version per name", "onev"),
            ("Examined in seeded random order", "examined"), ("Accepted", "accepted"),
            ("Duplicate of an already accepted dataset", "dup_acc"),
            ("Content copy of an excluded / development dataset", "dup_other"),
            ("Unsuitable target / minority class", "target"), ("Build error (incl.\\ isolated native crash)", "error")]
    lines = [r"\begin{tabular}{lrr}", r"\toprule", r"& Classification & Regression\\", r"\midrule"]
    lines += [f"{a} & {c[k]:,} & {r[k]:,}\\\\".replace(",", "{,}") for a, k in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_selection.tex").write_text("\n".join(lines) + "\n")


def tab_exact():
    """Section-6 coefficients from the exact engine (Fractions), for the paper's Table 1."""
    C1 = json.loads((ROOT / "results/exact/counterexamples.json").read_text())["C1"]
    het = {k: Fraction(v) for k, v in C1["het"].items()}
    ctl = {k: Fraction(v) for k, v in C1["control"].items()}
    lines = [r"\begin{tabular}{lcccc}", r"\toprule", r"Mask $m=(m_1,m_2)$ & 00 & 01 & 10 & 11\\", r"\midrule",
             "World 1 $a_m$ & " + " & ".join(f"${v.numerator}/{v.denominator}$" for v in het.values()) + r"\\",
             "World 2 $a_m$ & " + " & ".join(f"${v.numerator}/{v.denominator}$" for v in ctl.values()) + r"\\", r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_exact.tex").write_text("\n".join(lines) + "\n")


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    GEN.mkdir(parents=True, exist_ok=True)
    A = json.loads((CONF / "analysis_confirm.json").read_text())
    Dd = json.loads((CONF / "descriptive_confirm.json").read_text())
    fig_nonidentifiability()
    fig_confirm(A)
    tab_hypotheses(A)
    tab_descriptive(Dd)
    tab_e1(A)
    tab_selection()
    tab_exact()
    print("assets written")


if __name__ == "__main__":
    main()
