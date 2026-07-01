"""
promotion — ADAS #3 "safe self-evolve": the HUMAN-GATED, STORES-ONLY promotion step.

An ADAS search only *proposes*; a human *decides*. This module surfaces the best passed candidate and, ONLY on an
explicit human approval, appends a promotion record to a JSONL log. That log is a record of intent for a human to
act on later — it is NOT a deployment.

HARD SAFETY GUARANTEES:
- No auto-deploy. No editing of any production/runtime file. No touching secrets / auth / billing.
- promote() writes NOTHING unless `approved` is EXACTLY True (truthy-but-not-True, e.g. 1 or "yes", is refused).
- When approved, it writes to promotions_path ONLY — nowhere else.
- Offline. NO pixelle_video import (adas_domains must never touch prod runtime).

    propose_promotion(registry) -> best passed candidate record | None
    promote(candidate, *, approved: bool, promotions_path) -> {"promoted": bool, ...}
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def _sha(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8")).hexdigest()[:16]


def propose_promotion(registry):
    """Return the best PASSED candidate record (highest mean fitness), or None if none passed.

    Delegates to Registry.best(), which restricts to passed_all candidates when any exist. If nothing passed
    (or the registry is empty), returns None — never proposes a candidate that failed the hard gates.
    """
    best = registry.best()
    if best is None or not best.get("passed_all"):
        return None
    return best


def promote(candidate: dict, *, approved: bool, promotions_path) -> dict:
    """Append a promotion record for `candidate` to `promotions_path` — ONLY on explicit human approval.

    Returns {"promoted": False, "reason": "requires human approval"} and writes NOTHING unless `approved` is
    EXACTLY True. When approved, appends one JSONL line {name, code_hash, mean_score, ts=None} and returns
    {"promoted": True, ...}. Never deploys, never edits production, writes nowhere but promotions_path.
    """
    if approved is not True:                       # identity check: reject False/None/1/"yes"/… — human-gated
        return {"promoted": False, "reason": "requires human approval"}

    code_hash = candidate.get("code_hash") or _sha(candidate.get("code", ""))
    mean_score = candidate.get("mean_score")
    if mean_score is None:
        mean_score = (candidate.get("fitness", {}) or {}).get("mean")
    record = {"name": candidate.get("name"), "code_hash": code_hash,
              "mean_score": mean_score, "ts": None}   # ts=None: deterministic, human stamps on real action

    p = Path(promotions_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:          # append-only: never clobber prior promotions
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return {"promoted": True, **record}
