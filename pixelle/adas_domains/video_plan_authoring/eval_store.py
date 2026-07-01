"""
eval_store — capture REAL video-plan project outcomes as an ADAS eval-set (ADAS #3, safe self-evolve).

After a project ships, append its outcome here; over time this REAL set replaces the toy briefs so ADAS learns
from actual shipped work. The human RATING (e.g. the Aloe 4/10) is the key learning signal: low-rated outcomes
become negative examples, high-rated ones positive. Append-only JSONL; offline; NO pixelle_video import.

SAFETY: this module only STORES and LOADS. It never auto-applies a plan and never promotes an ADAS winner —
promotion stays human-gated elsewhere. Nothing here touches production runtime.

    record_outcome(store_path, *, product, brief, ...) -> record(dict)   # appends one outcome
    load_eval_set(store_path) -> [record]                                # tolerant of corrupt lines
    to_tasks(records) -> [brief]                                         # real briefs as ADAS tasks
    split_by_rating(records, threshold=7.0) -> {positive, negative, unrated}
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional


def record_outcome(store_path, *, product: str, brief: dict, plan: Optional[dict] = None,
                   render_path: str = "", human_rating=None, human_notes: str = "",
                   taste_issues=None, ts: Optional[str] = None) -> dict:
    rec = {"product": product, "brief": brief, "plan": plan, "render_path": render_path,
           "human_rating": human_rating, "human_notes": human_notes,
           "taste_issues": list(taste_issues or []), "ts": ts}
    p = Path(store_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def load_eval_set(store_path) -> list:
    p = Path(store_path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            continue          # skip a corrupt line rather than crash the whole load
    return out


def to_tasks(records) -> list:
    """Real shipped briefs, in ADAS task shape (so search evaluates candidates on REAL briefs, not toy)."""
    return [r["brief"] for r in records
            if isinstance(r.get("brief"), dict) and r["brief"].get("product")]


def split_by_rating(records, threshold: float = 7.0) -> dict:
    """Partition by the human rating: >=threshold positive, <threshold negative, None unrated."""
    pos, neg, un = [], [], []
    for r in records:
        rt = r.get("human_rating")
        if rt is None:
            un.append(r)
        elif float(rt) >= threshold:
            pos.append(r)
        else:
            neg.append(r)
    return {"positive": pos, "negative": neg, "unrated": un}
