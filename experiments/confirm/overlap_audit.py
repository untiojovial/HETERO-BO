"""POST-HOC audit (after the confirmatory analysis): datasets of the confirmatory sample that come from the same
source as a dataset of the development corpus, and re-analysis of H3', H5a, H5b without them.  The preregistered
primary analysis (analysis_confirm.json) is unchanged; see protocols/DEVIATIONS.md D-C5 and D-C6.

Sources of evidence:
  * record_overlap.json (record_overlap.py): the actual rows coincide;
  * DOCUMENTED: same source according to the dataset documentation, not detectable by comparing rows.
The first version of this audit (D-C5: 13 datasets, a manual list plus a same-task fingerprint rule) missed five
datasets and contained two false positives; it is superseded by this one."""
import json
from pathlib import Path

from scipy.stats import binomtest

BASE = Path(__file__).resolve().parents[2] / "results/confirm"
P0, ALPHA = 0.6, 0.10
DOCUMENTED = {
    "openml-48185": "TabClustPFN-openml-16 = subsample of mfeat-karhunen: same digits as mfeat-factors, other features",
    "openml-48190": "TabClustPFN-uci-breast = breast_cancer without incomplete rows (all columns categorical, recoded)",
    "openml-1213": "BNG(mv) = synthetic resample generated from mv (344_mv in the corpus); not the same rows",
}


def main():
    ro = json.loads((BASE / "record_overlap.json").read_text())
    info = {d["key"]: (t, d["name"]) for t in ("classification", "regression")
            for d in json.loads((BASE / f"manifest_{t}.json").read_text())["datasets"]}
    ev = {}
    for r in ro["pairs"]:
        if r["overlap"] and r["kind"] == "development":
            ev.setdefault(r["a"], []).append(f"rows coincide with {r['b']} {r['name_b']} (match {r['match']:.2f}, chance {r['null']:.2f})")
    n_rec = len(ev)
    for k, why in DOCUMENTED.items():
        ev.setdefault(k, []).append("documented: " + why)
    inside = [[r["a"], r["name_a"], r["task_a"], r["b"], r["name_b"], r["task_b"]] for r in ro["pairs"]
              if r["overlap"] and r["kind"] == "within_confirmatory"]
    rows = json.loads((BASE / "analysis_confirm.json").read_text())["rows"]

    def test(task, arm, drop):
        S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == 0.5 and r["ucb"] <= ALPHA
             and r["dataset"] not in drop]
        k = sum(r["U"]["0.1"] <= ALPHA for r in S)
        return dict(n_scalar_safe=len(S), robust=k, proportion=k / len(S),
                    p=float(binomtest(k, len(S), P0, alternative="greater").pvalue))
    sens = {"H3'": test("classification", "transfer", ev), "H5a": test("classification", "icm", ev),
            "H5b": test("regression", "transfer", ev)}
    run = 0.0
    for i, h in enumerate(sorted(sens, key=lambda h: sens[h]["p"])):
        run = max(run, min(1.0, (3 - i) * sens[h]["p"]))
        sens[h]["p_holm"] = run
    out = dict(note="POST-HOC audit and sensitivity analysis (D-C5, D-C6); not part of the preregistered analysis",
               n_same_source=len(ev), n_row_verified=n_rec,
               by_panel={t: sum(info[k][0] == t for k in ev) for t in ("classification", "regression")},
               same_source=[dict(key=k, name=info[k][1], task=info[k][0], evidence=v) for k, v in sorted(ev.items())],
               same_rows_within_sample=inside, sensitivity_without_them=sens)
    (BASE / "overlap_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
