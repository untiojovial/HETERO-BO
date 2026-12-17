"""CONFIRMATORY data selection (option A, protocols/CONFIRMATORY_PROTOCOL.md §A).  FROZEN RULE.

Candidates: every active OpenML dataset (paged /data/list/status/active), metadata only.
  1. coupled-harm-bo eligibility rules (corpus.eligible_meta) for the task.
  2. Exclude every OpenML did that appears anywhere in the coupled-harm-bo manifests (datasets, duplicates,
     excluded, both tasks), names matching corpus.ARTIFICIAL or corpus.ANONYMISED, and keep one version per
     normalised name (the highest active version).
  3. Order the remaining candidates by a seeded permutation (seed 20261217 + task offset).
  4. In that order, build each dataset with corpus.build_one (same download, checksum and preprocessing rules)
     and accept it if status == 'ok', it is not artificial/anonymised, and it is not a duplicate
     (corpus.same_dataset) of any coupled-harm-bo corpus dataset or of an already accepted one.
  5. Stop at TARGET = 90 accepted datasets per task.
Writes results/confirm/manifest_<task>.json (identifiers, versions, checksums, fingerprints, the full ordered
decision log).  No HPO outcome is computed here.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
import os  # noqa: E402
BASE = Path(os.environ.get("HETEROBO_CONFIRM_DIR", ROOT / "results/confirm"))   # dry runs use another directory
sys.path.insert(0, str(ROOT))
from reference.adapters.upstream import import_corpus, upstream_root  # noqa: E402

TARGET = 90
SEED = 20261217


def chb_exclusions(root):
    dids, entries = set(), []
    for f in ("corpus_manifest.json", "corpus_manifest_regression.json"):
        m = json.loads((root / "coupling_paper/phase2/results" / f).read_text())
        for section in ("datasets", "duplicates", "excluded"):
            for d in m.get(section, []):
                k = d.get("key", "")
                if k.startswith("openml-"):
                    dids.add(int(k.split("-")[1]))
        entries += [d for d in m["datasets"] if "fingerprint" in d and "signature" in d]
    return dids, entries


def list_active(corpus):
    """Page through the active-dataset list; stop only on OpenML's 'no results' answer (HTTP 412), never on a
    transient error (those are retried by corpus.get and then raised, so a partial list cannot pass silently)."""
    import urllib.error
    rows, offset = [], 0
    while True:
        try:
            js = json.loads(corpus.get(f"{corpus.OPENML}/data/list/status/active/limit/1000/offset/{offset}"))
        except urllib.error.HTTPError as e:
            if e.code == 412:
                break
            raise
        batch = js.get("data", {}).get("dataset", [])
        if not batch:
            break
        for d in batch:
            q = {x["name"]: float(x["value"]) for x in d.get("quality", []) if x.get("value") not in (None, "")}
            rows.append(dict(source="openml", key=f"openml-{d['did']}", did=int(d["did"]), name=d["name"],
                             version=int(d["version"]), rows=q.get("NumberOfInstances"), features=q.get("NumberOfFeatures"),
                             classes=q.get("NumberOfClasses"), minority=q.get("MinorityClassSize"),
                             missing=q.get("NumberOfMissingValues"), suites=["OpenML-active"]))
        offset += 1000
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["classification", "regression"], required=True)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=BASE)
    args = ap.parse_args()
    corpus = import_corpus()
    corpus.TASK = args.task
    root = upstream_root()
    chb_dids, chb_entries = chb_exclusions(root)
    cands = list_active(corpus)
    log = dict(listed=len(cands))
    cands = [r for r in cands if corpus.eligible_meta(r)[0]]
    log["meta_eligible"] = len(cands)
    cands = [r for r in cands if r["did"] not in chb_dids and not corpus.ARTIFICIAL.search(corpus.strip_prefix(r["name"]))
             and not corpus.ANONYMISED.search(r["name"])]
    log["after_chb_and_name_exclusions"] = len(cands)
    best = {}
    for r in cands:                                   # one version per normalised name: highest version
        k = corpus.norm_name(r["name"])
        if k not in best or (r["version"], r["did"]) > (best[k]["version"], best[k]["did"]):
            best[k] = r
    cands = sorted(best.values(), key=lambda r: r["did"])
    log["one_version_per_name"] = len(cands)
    rng = np.random.default_rng(SEED + (0 if args.task == "classification" else 1))
    order = [cands[i] for i in rng.permutation(len(cands))]
    args.cache.mkdir(parents=True, exist_ok=True)
    accepted, decisions = [], []
    for r in order:
        if len(accepted) >= TARGET:
            break
        b = corpus.build_one(r, args.cache)
        reason = None
        if b["status"] != "ok":
            reason = f"{b['status']}: {b.get('reason')}"
        elif b["artificial"] or b["anonymised"]:
            reason = "artificial/anonymised"
        else:
            dup = next((e["key"] for e in chb_entries if corpus.same_dataset(e, b)), None) or \
                next((e["key"] for e in accepted if corpus.same_dataset(e, b)), None)
            if dup:
                reason = f"duplicate of {dup}"
        decisions.append(dict(key=r["key"], name=r["name"], accepted=reason is None, reason=reason))
        if reason is None:
            accepted.append(b)
        print(r["key"], r["name"], "ACCEPT" if reason is None else reason, flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    man = dict(task=args.task, rule="protocols/CONFIRMATORY_PROTOCOL.md §A", seed=SEED, target=TARGET, counts=log,
               n_accepted=len(accepted), datasets=accepted, decisions=decisions)
    (args.out / f"manifest_{args.task}.json").write_text(json.dumps(man, indent=1, default=str) + "\n")
    print(json.dumps(dict(counts=log, accepted=len(accepted), examined=len(decisions))))


if __name__ == "__main__":
    main()
