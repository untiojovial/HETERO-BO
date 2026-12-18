"""POST-HOC audit (written AFTER the confirmatory analysis, prompted by the internal adversarial review):
overlap between the confirmatory datasets and the development corpus of coupled-harm-bo, and a sensitivity
re-analysis of H3', H5a, H5b without the suspect datasets. This does NOT replace the preregistered primary
analysis (results/confirm/analysis_confirm.json), which stands as computed; see protocols/DEVIATIONS.md D-C5.

Two sources of suspicion:
  (a) automatic: same number of rows (within 2 %) and the same fingerprint (class proportions within 0.02, or
      target quantiles within 2 % relative) as a development dataset, WITHOUT requiring equal feature counts
      (the frozen D-C2 rule required them, which is how some copies passed);
  (b) manual: record-level relations known from the dataset documentation (same underlying records with
      another target, a subset, or a renamed re-upload), each with its reason.
"""
import json
import sys
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import upstream_root  # noqa: E402

BASE = ROOT / "results/confirm"
P0, ALPHA = 0.6, 0.10

MANUAL = {
    "openml-46863": "Fetal_cardiotocography = cardiotocography (openml-1466): 2126 rows, identical 10-class proportions",
    "openml-46286": "communities_and_crime = us_crime (openml-42730): 1994 rows, identical target quantiles",
    "openml-41969": "crimecommunitynums2: same 1994 Communities-and-Crime records as us_crime, other target",
    "openml-43891": "communities-and-crime-binary: same records as us_crime, binarized target",
    "openml-46298": "electrical_grid_stability (classification) = grid_stability (openml-44973) with a class target",
    "openml-204": "cholesterol: same 303 Cleveland heart records as heart_disease_cleveland, other target",
    "openml-53": "heart-statlog: 270-record Statlog subset of the Cleveland heart data",
    "openml-40474": "thyroid-allbp: Garavan thyroid records (sick, openml-38); named as a copy in D-C2 yet accepted",
    "openml-48185": "TabClustPFN-openml-16: re-upload of mfeat-karhunen (duplicate of mfeat-factors in the corpus)",
    "openml-48190": "TabClustPFN-uci-breast: breast_cancer (pmlb) minus rows with missing values",
    "openml-1005": "glass: superset of glass2 (pmlb) in the corpus",
}


def close(fa, fb, task):
    if abs(fa[0] - fb[0]) > 0.02 * max(fa[0], fb[0]):
        return False
    a, b = fa[1], fb[1]
    if len(a) != len(b):
        return False
    if task == "classification":
        return all(abs(x - y) <= 0.02 for x, y in zip(sorted(a), sorted(b)))
    return all(abs(x - y) <= 0.02 * max(abs(x), abs(y), 1e-9) for x, y in zip(a, b))


def main():
    up = upstream_root() / "coupling_paper/phase2/results"
    dev = {"classification": json.loads((up / "corpus_manifest.json").read_text())["datasets"],
           "regression": json.loads((up / "corpus_manifest_regression.json").read_text())["datasets"]}
    dev_all = [(t, d) for t in dev for d in dev[t]]
    conf = {t: json.loads((BASE / f"manifest_{t}.json").read_text())["datasets"] for t in dev}
    suspects = {}
    for t, ds in conf.items():
        for d in ds:
            hits = [f"{dd['key']} {dd['name']} ({tt})" for tt, dd in dev_all
                    if tt == t and d.get("fingerprint") and dd.get("fingerprint") and close(d["fingerprint"], dd["fingerprint"], t)]
            reasons = []
            if hits:
                reasons.append("automatic fingerprint match (feature count ignored): " + "; ".join(hits))
            if d["key"] in MANUAL:
                reasons.append("manual: " + MANUAL[d["key"]])
            if reasons:
                suspects[(t, d["key"])] = dict(task=t, key=d["key"], name=d["name"], reasons=reasons)
    names = {t: {d["name"] for d in conf[t]} for t in conf}
    cross = sorted(names["classification"] & names["regression"])
    A = json.loads((BASE / "analysis_confirm.json").read_text())
    rows = A["rows"]

    def test(task, arm, drop):
        S = [r for r in rows if r["task"] == task and r["arm"] == arm and r["centre"] == 0.5 and r["ucb"] <= ALPHA
             and (task, r["dataset"]) not in drop]
        k = sum(r["U"]["0.1"] <= ALPHA for r in S)
        return dict(n_scalar_safe=len(S), robust=k, proportion=k / len(S),
                    p=float(binomtest(k, len(S), P0, alternative="greater").pvalue))
    drop = set(suspects)
    sens = {"H3'": test("classification", "transfer", drop), "H5a": test("classification", "icm", drop),
            "H5b": test("regression", "transfer", drop)}
    ps = sorted(sens, key=lambda h: sens[h]["p"])
    run = 0.0
    for i, h in enumerate(ps):
        run = max(run, min(1.0, (len(ps) - i) * sens[h]["p"]))
        sens[h]["p_holm"] = run
    out = dict(note="POST-HOC audit and sensitivity analysis; not part of the preregistered analysis",
               n_suspects={t: sum(1 for k in suspects if k[0] == t) for t in conf},
               suspects=list(suspects.values()), names_in_both_panels=cross, sensitivity_without_suspects=sens)
    (BASE / "overlap_audit.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "suspects"}, indent=1))
    for s in out["suspects"]:
        print(s["task"][:5], s["key"], s["name"], "|", " || ".join(s["reasons"])[:200])


if __name__ == "__main__":
    main()
