"""
runninghub_i2v — SAFE, COST-CONTROLLED orchestration for AI image-to-video (RunningHub → Seedance/Kling/Wan).

WHAT THIS IS
  Pure orchestration + cost governance. It decides WHETHER a paid generation may happen, dedups so the same
  shot never generates (or pays) twice, and caps spend per video. The actual HTTP call to RunningHub is an
  INJECTED `run_client` — this module imports ONLY the standard library (json/os/hashlib), never `requests`.
  So: no network, no money, no secrets in tests or CI; the real client lives at the call site.

WHY (the user's cost problem — "$3/clip, chưa tính chỉnh sửa"): a naive 6-shot video with retries is ~$36.
Disciplined it is ~$3-6 one-time, amortised to cents. The three mechanisms here enforce that discipline so it
does not depend on anyone remembering it:
  1. CACHE / dedup  — job_key(image, prompt, tier, **params); an identical job returns the cached clip, cost 0.
                      A re-render or an accidental double-call NEVER re-spends.
  2. BUDGET CAP     — a per-video Budget; a generation that would exceed the remaining budget is REFUSED.
  3. DRAFT-TIER default — tier defaults to "draft" (coin/free): lock prompt+motion cheaply. A PAID tier
                      (seedance/kling) additionally requires an explicit human `approved=True` (finalize gate).

Optional injected gates (compliance(prompt), and you can add a vision-QA at the call site) run BEFORE any spend.
NOTHING here trains, deploys, or calls an API on its own.
"""
from __future__ import annotations

import hashlib
import json
import os
from typing import Any, Callable, Dict, List, Optional

# tiers: draft/wan = free (coin) for locking prompt+motion; seedance/kling = paid, need human finalize.
TIERS: Dict[str, Dict[str, Any]] = {
    "draft":    {"usd": 0.0, "paid": False, "note": "coin/free draft — lock prompt & motion here first"},
    "wan":      {"usd": 0.0, "paid": False, "note": "Wan lightning (coin) — weak but free"},
    "seedance": {"usd": 3.0, "paid": True,  "note": "Seedance i2v — cinematic, ~USD3/clip"},
    "kling":    {"usd": 3.0, "paid": True,  "note": "Kling i2v — cinematic, ~USD3/clip"},
}
DEFAULT_TIER = "draft"


def job_key(image: str, prompt: str, tier: str = DEFAULT_TIER, **params: Any) -> str:
    """Stable dedup key for one generation. Same (image, prompt, tier, params) → same key → cache hit."""
    payload = json.dumps({"image": image, "prompt": prompt, "tier": tier, "params": params},
                         sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def estimate_cost(n_shots: int, tier: str = "seedance") -> float:
    return round(int(n_shots) * TIERS.get(tier, {}).get("usd", 0.0), 2)


class Budget:
    """Per-video USD budget. Never spends on its own — generate_shot charges it only on a real paid call."""
    def __init__(self, total_usd: float):
        self.total = float(total_usd)
        self._spent = 0.0

    def spent(self) -> float:
        return round(self._spent, 4)

    def remaining(self) -> float:
        return round(max(0.0, self.total - self._spent), 4)

    def can_afford(self, usd: float) -> bool:
        return float(usd) <= self.remaining() + 1e-9

    def charge(self, usd: float) -> None:
        self._spent = min(self.total, self._spent + float(usd))


# ------------------------------------------------------------------ cache manifest (append-only JSONL)
def load_manifest(path: str) -> Dict[str, dict]:
    """job_key -> {path, tier, cost, ts}. Last write wins; corrupt lines skipped; missing file -> {}."""
    out: Dict[str, dict] = {}
    if not os.path.exists(path):
        return out
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if isinstance(rec, dict) and rec.get("key"):
                    out[rec["key"]] = rec
            except (ValueError, TypeError):
                continue
    return out


def _record(path: str, entry: dict) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def plan_generation(shots: List[Any], *, budget_usd: float, tier: str = "seedance") -> dict:
    """Greedily keep only the shots that fit inside budget_usd at `tier`; the rest are SKIPPED (surface them —
    silent truncation reads as 'covered everything'). Encourages: AI only for the 1-2 hero shots."""
    unit = TIERS.get(tier, {}).get("usd", 0.0)
    approved, skipped, spent = [], [], 0.0
    for s in shots:
        if spent + unit <= float(budget_usd) + 1e-9:
            approved.append(s)
            spent += unit
        else:
            skipped.append(s)
    return {"approved": approved, "skipped": skipped, "est_cost": round(spent, 2), "unit": unit, "tier": tier}


def generate_shot(*, image: str, prompt: str, manifest_path: str, out_dir: str,
                  run_client: Callable[..., dict], tier: str = DEFAULT_TIER,
                  approved: bool = False, budget: Optional[Budget] = None,
                  compliance: Optional[Callable[[str], dict]] = None,
                  ts: Optional[str] = None, **params: Any) -> dict:
    """Generate ONE i2v clip, subject to the cost gates. Returns {ok, cached, path, cost, reason?}.

    Order of gates (all BEFORE any spend): cache hit → return free · unknown tier → refuse · paid tier needs
    approved=True → refuse · compliance(prompt) → refuse · budget can't afford → refuse. Only then does it call
    the injected run_client (the real RunningHub HTTP call), charge the budget, and record the cache entry.
    """
    key = job_key(image, prompt, tier, **params)
    manifest = load_manifest(manifest_path)
    hit = manifest.get(key)
    if hit and os.path.exists(hit.get("path", "")):
        return {"ok": True, "cached": True, "path": hit["path"], "cost": 0.0, "reason": "cache hit", "key": key}

    tier_info = TIERS.get(tier)
    if tier_info is None:
        return {"ok": False, "cached": False, "path": None, "cost": 0.0,
                "reason": f"unknown tier: {tier}", "key": key}
    cost = float(tier_info["usd"])

    if tier_info["paid"] and approved is not True:
        return {"ok": False, "cached": False, "path": None, "cost": 0.0,
                "reason": "paid tier requires human approval (draft is the default — lock it there first)", "key": key}

    if compliance is not None:
        c = compliance(prompt) or {}
        if not c.get("ok", True):
            return {"ok": False, "cached": False, "path": None, "cost": 0.0,
                    "reason": "compliance: " + str(c.get("reason", "prompt rejected")), "key": key}

    if budget is not None and cost > 0 and not budget.can_afford(cost):
        return {"ok": False, "cached": False, "path": None, "cost": 0.0,
                "reason": f"over budget (need ${cost}, have ${budget.remaining()})", "key": key}

    # ---- the ONLY place a cent is spent: the injected client makes the real call + stages the clip ----
    res = run_client(image=image, prompt=prompt, tier=tier) or {}
    path = res.get("path")
    if not path:
        return {"ok": False, "cached": False, "path": None, "cost": 0.0,
                "reason": "client returned no clip path (not charged)", "key": key}
    if budget is not None and cost > 0:
        budget.charge(cost)
    _record(manifest_path, {"key": key, "path": path, "tier": tier, "cost": cost, "prompt": prompt, "ts": ts})
    return {"ok": True, "cached": False, "path": path, "cost": cost, "key": key}
