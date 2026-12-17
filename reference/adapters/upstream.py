"""Hash-verified, read-only access to the pinned coupled-harm-bo reference implementations.

Set ``HETEROBO_UPSTREAM`` to a checkout of https://github.com/untiojovial/coupled-harm-bo at commit
10169685bab2016803e7d9d392508284608f9f17 (default: ../untiojovial/coupled-harm-bo next to this repo).
Every file listed in ``reference/upstream_manifest.json`` is checked against its SHA-256 before import.
Nothing upstream is modified.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "upstream_manifest.json"


def upstream_root() -> Path:
    default = Path(__file__).resolve().parents[3] / "untiojovial" / "coupled-harm-bo"
    return Path(os.environ.get("HETEROBO_UPSTREAM", default))


def verify() -> Path:
    root = upstream_root()
    manifest = json.loads(MANIFEST.read_text())
    for rel, digest in manifest["files_sha256"].items():
        got = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        if got != digest:
            raise RuntimeError(f"upstream file {rel} does not match the pinned hash")
    return root


def import_reference():
    """Return ``(AdaptiveTransfer, Source, FixedICM)`` from the verified upstream snapshot."""
    root = verify()
    ref = str(root / "reference")
    if ref not in sys.path:
        sys.path.insert(0, ref)
    from research_grasping.contextual_transfer.baselines import FixedICM  # type: ignore
    from research_grasping.contextual_transfer.model import AdaptiveTransfer, Source  # type: ignore
    return AdaptiveTransfer, Source, FixedICM


def import_study():
    """Return the frozen phase-3 modules ``(common, episodes)`` of coupled-harm-bo (read-only, hash-verified)."""
    root = verify()
    for sub in ("reference", "coupling_paper/study"):
        p = str(root / sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    import common  # type: ignore
    import episodes  # type: ignore
    return common, episodes


def import_phase5_runner():
    """Return the frozen phase-5 chronological ``Runner`` class (read-only, hash-verified)."""
    root = verify()
    import_study()
    p = str(root / "coupling_paper/phase5")
    if p not in sys.path:
        sys.path.insert(0, p)
    import episodes5  # type: ignore
    return episodes5.Runner


def import_corpus():
    """Return the frozen phase-2 corpus builder module of coupled-harm-bo (read-only, hash-verified)."""
    root = verify()
    p = str(root / "coupling_paper/phase2")
    if p not in sys.path:
        sys.path.insert(0, p)
    import corpus  # type: ignore
    return corpus


def import_tables():
    """Return the frozen phase-3 table builder module (``tables.one``, ``tables.fit_score``)."""
    import_study()
    import tables  # type: ignore
    return tables
