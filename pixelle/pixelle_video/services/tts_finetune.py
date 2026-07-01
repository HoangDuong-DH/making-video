"""
tts_finetune — SAFE orchestration scaffold for PERIODIC voice finetuning of the free local
VieNeu-TTS (D:/KOC-Video-Studio/openmontage/vieneu).

WHAT THIS IS
  Pure orchestration + registry + gate logic. It answers "which checkpoint is live, is a candidate
  actually better, and may we promote it?" — nothing else.

WHAT THIS IS NOT (hard boundary, do not cross):
  - This is NOT daily-auto. Finetuning is a PERIODIC, human-initiated event — never a cron that
    ships new voices on its own. Every promotion crosses a human-approval gate (approved=True).
  - No training, no model download, no checkpoint writing, no audio processing, no network, no
    deploy. This module imports ONLY the standard library (json, os) — no torch/soundfile/librosa/
    requests/subprocess. Quality metrics (WER, speaker similarity, MOS) are INJECTED by the caller;
    we never compute them here.

SAFETY MODEL
  1. Consent gate — a clip is stored for training ONLY when consent is literally True (explicit
     opt-in; truthy-but-not-True is rejected).
  2. Versioned registry — every checkpoint and every activation is appended, never overwritten, so
     full history is retained and rollback is always possible.
  3. Eval gate — a candidate is "better" only if NO tracked metric regressed (missing metrics are
     ignored, not treated as failures).
  4. Human gate — activation / promotion is refused unless approved is exactly True.
  5. Rollback — reverting to the immediately-previous active checkpoint is always available.

STORAGE
  Append-only JSONL. Datasets and the checkpoint registry are separate files chosen by the caller.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple


# ============================================================================= internal JSONL helpers
def _append_jsonl(path: str, record: Dict[str, Any]) -> None:
    """Append one JSON record as a line. Creates parent dirs if needed."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _read_jsonl(path: str) -> List[Dict[str, Any]]:
    """Read all JSON records; tolerate a corrupt line (skip it). Missing file -> []."""
    if not os.path.exists(path):
        return []
    out: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except (ValueError, TypeError):
                # corrupt / partially-written line — skip, do not crash
                continue
    return out


# ============================================================================= 1) dataset (consent)
def record_clip(
    store_path: str,
    *,
    wav_path: str,
    text: str,
    speaker: str,
    consent: bool,
    ts: Optional[str] = None,
) -> Dict[str, Any]:
    """Record one training clip — ONLY with explicit consent.

    Consent must be literally True (an explicit opt-in). Anything else (False, None, a truthy int
    or string) is rejected and nothing is written.
    Returns {"stored": True, ...record} or {"stored": False, "reason": "no consent"}.
    """
    if consent is not True:
        return {"stored": False, "reason": "no consent"}
    record = {
        "wav_path": wav_path,
        "text": text,
        "speaker": speaker,
        "consent": True,
        "ts": ts,
    }
    _append_jsonl(store_path, record)
    return {"stored": True, **record}


def load_dataset(store_path: str) -> List[Dict[str, Any]]:
    """Return all recorded clips. Tolerant of a corrupt line; missing file -> []."""
    return _read_jsonl(store_path)


# ============================================================================= 2) checkpoint registry
# The registry is an append-only event log — lines are NEVER rewritten or deleted, so full history
# is always on disk. Three record kinds:
#   {"kind": "register", "checkpoint_id", "parent", "metrics", "ts"}
#   {"kind": "activate", "checkpoint_id", "approved": True, "ts"}
#   {"kind": "rollback", "to", "from", "ts"}
# The LIVE active pointer is derived by replaying the event log as an undo stack: an `activate`
# pushes its checkpoint_id, a `rollback` pops the top. This makes repeated rollbacks walk strictly
# backwards (c3 -> c2 -> c1) instead of bouncing between the two most-recent ids.

_KIND_REGISTER = "register"
_KIND_ACTIVATE = "activate"
_KIND_ROLLBACK = "rollback"


def register_checkpoint(
    reg_path: str,
    *,
    checkpoint_id: str,
    parent: Optional[str] = None,
    metrics: Optional[Dict[str, Any]] = None,
    ts: Optional[str] = None,
) -> Dict[str, Any]:
    """Append a checkpoint record to the registry. Registering does NOT activate it."""
    record = {
        "kind": _KIND_REGISTER,
        "checkpoint_id": checkpoint_id,
        "parent": parent,
        "metrics": metrics,
        "ts": ts,
    }
    _append_jsonl(reg_path, record)
    return {"ok": True, **record}


def _active_stack(reg_path: str) -> List[str]:
    """Replay the event log into the live active-checkpoint stack.

    `activate` pushes; `rollback` pops. The stack TOP is the current active checkpoint. This is
    derived purely from the append-only log — nothing on disk is mutated.
    """
    stack: List[str] = []
    for r in _read_jsonl(reg_path):
        kind = r.get("kind")
        if kind == _KIND_ACTIVATE and r.get("checkpoint_id") is not None:
            stack.append(r["checkpoint_id"])
        elif kind == _KIND_ROLLBACK and stack:
            stack.pop()
    return stack


def current(reg_path: str) -> Optional[str]:
    """The checkpoint_id currently marked active, or None if none is active."""
    stack = _active_stack(reg_path)
    return stack[-1] if stack else None


def _is_registered(reg_path: str, checkpoint_id: str) -> bool:
    return any(
        r.get("kind") == _KIND_REGISTER and r.get("checkpoint_id") == checkpoint_id
        for r in _read_jsonl(reg_path)
    )


def set_current(
    reg_path: str,
    checkpoint_id: str,
    *,
    approved: bool,
    ts: Optional[str] = None,
) -> Dict[str, Any]:
    """Mark `checkpoint_id` as the active checkpoint — ONLY with explicit human approval.

    Refuses unless approved is exactly True (returns {"ok": False, "reason": "requires human
    approval"}). On approval, appends an activate event; the previous active id remains in history
    so rollback stays possible.
    """
    if approved is not True:
        return {"ok": False, "reason": "requires human approval"}
    if not _is_registered(reg_path, checkpoint_id):
        return {"ok": False, "reason": f"unknown checkpoint: {checkpoint_id}"}
    _append_jsonl(
        reg_path,
        {"kind": _KIND_ACTIVATE, "checkpoint_id": checkpoint_id, "approved": True, "ts": ts},
    )
    return {"ok": True, "current": checkpoint_id}


def rollback(reg_path: str, *, ts: Optional[str] = None) -> Optional[str]:
    """Revert `current` to the immediately-previous active checkpoint (undo-stack pop).

    Appends a `rollback` event — no log line is ever removed, so history is fully retained on disk.
    Repeated calls walk strictly backwards (c3 -> c2 -> c1). Returns the id now active after the
    pop, or None if there is no earlier checkpoint to return to (in which case nothing is written).
    """
    stack = _active_stack(reg_path)
    if len(stack) < 2:
        # nothing beneath the current tip (or nothing active at all) -> cannot roll back
        return None
    cur = stack[-1]
    target = stack[-2]
    _append_jsonl(
        reg_path,
        {"kind": _KIND_ROLLBACK, "to": target, "from": cur, "ts": ts},
    )
    return target


# ============================================================================= 3) eval-gate
def is_better(
    candidate_metrics: Dict[str, float],
    baseline_metrics: Dict[str, float],
    *,
    lower_is_better: Tuple[str, ...] = ("wer",),
    higher_is_better: Tuple[str, ...] = ("speaker_sim", "mos"),
) -> Dict[str, Any]:
    """Decide whether `candidate_metrics` is better than `baseline_metrics`.

    "better" is True only if NO lower_is_better metric got worse (increased) AND NO higher_is_better
    metric got worse (decreased). A metric absent from either side is IGNORED (not a failure).
    Returns {"better": bool, "deltas": {metric: candidate-baseline}, "reasons": [...]}.
    """
    deltas: Dict[str, float] = {}
    reasons: List[str] = []
    better = True

    def _delta(metric: str) -> Optional[float]:
        if metric not in candidate_metrics or metric not in baseline_metrics:
            return None
        d = float(candidate_metrics[metric]) - float(baseline_metrics[metric])
        deltas[metric] = d
        return d

    for m in lower_is_better:
        d = _delta(m)
        if d is not None and d > 0:  # increased => worse
            better = False
            reasons.append(f"{m} regressed by {d:+.4f} (lower is better)")

    for m in higher_is_better:
        d = _delta(m)
        if d is not None and d < 0:  # decreased => worse
            better = False
            reasons.append(f"{m} regressed by {d:+.4f} (higher is better)")

    if better:
        reasons.append("no tracked metric regressed")
    return {"better": better, "deltas": deltas, "reasons": reasons}


# ============================================================================= 4) gated promotion
def promote_checkpoint(
    reg_path: str,
    checkpoint_id: str,
    candidate_metrics: Dict[str, float],
    baseline_metrics: Dict[str, float],
    *,
    approved: bool,
    ts: Optional[str] = None,
) -> Dict[str, Any]:
    """Promote (activate) `checkpoint_id` ONLY if the eval-gate passes AND a human approved.

    Refuses (never activates) when approved is not True, or when is_better(...) is False. This
    function NEVER trains and NEVER deploys — it only flips the active pointer in the registry via
    set_current, subject to both gates.
    Returns {"ok": True, "current": id, "gate": {...}} or {"ok": False, "reason": ..., "gate": {...}}.
    """
    if approved is not True:
        return {"ok": False, "reason": "requires human approval"}

    gate = is_better(candidate_metrics, baseline_metrics)
    if not gate["better"]:
        return {"ok": False, "reason": "candidate is not better (eval-gate)", "gate": gate}

    res = set_current(reg_path, checkpoint_id, approved=True, ts=ts)
    if not res.get("ok"):
        return {"ok": False, "reason": res.get("reason", "activation refused"), "gate": gate}
    return {"ok": True, "current": checkpoint_id, "gate": gate}
