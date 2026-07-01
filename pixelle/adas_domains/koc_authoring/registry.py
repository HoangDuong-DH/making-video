"""
registry — the ADAS archive: an append-only, STRUCTURED store of candidates + their measured fitness (never a
string fitness). Also records REJECTS (static-invalid / unparseable meta output) so a run is fully auditable.
Persisted as JSON. Optional injected clock keeps it deterministic under test (default: no timestamps).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable, Optional


def _sha(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8")).hexdigest()[:16]


class Registry:
    def __init__(self, path: Optional[str] = None, *, eval_set_version: str = "toy-v1",
                 now: Optional[Callable[[], str]] = None):
        self.path = Path(path) if path else None
        self.eval_set_version = eval_set_version
        self._now = now
        self.records: list[dict] = []
        self.rejects: list[dict] = []

    # -- writes ---------------------------------------------------------------
    def add(self, record: dict) -> dict:
        rec = dict(record)
        rec.setdefault("code_hash", _sha(rec.get("code", "")))
        if rec.get("prompt") is not None and "prompt_hash" not in rec:
            rec["prompt_hash"] = _sha(rec["prompt"])
        rec["eval_set_version"] = self.eval_set_version
        if self._now:
            rec["ts"] = self._now()
        self.records.append(rec)
        self.save()
        return rec

    def log_reject(self, reason: str, generation, *, name: str = "", raw_tail: str = "") -> dict:
        rej = {"generation": generation, "reason": reason, "name": name, "raw_tail": raw_tail}
        if self._now:
            rej["ts"] = self._now()
        self.rejects.append(rej)
        self.save()
        return rej

    # -- reads ----------------------------------------------------------------
    def best(self) -> Optional[dict]:
        passed = [r for r in self.records if r.get("passed_all")]
        pool = passed or self.records
        if not pool:
            return None
        return max(pool, key=lambda r: (r.get("fitness", {}) or {}).get("mean", 0.0))

    def summary(self) -> dict:
        b = self.best()
        return {
            "eval_set_version": self.eval_set_version,
            "n_records": len(self.records),
            "n_rejects": len(self.rejects),
            "best": None if not b else {
                "name": b.get("name"), "generation": b.get("generation"),
                "mean_score": (b.get("fitness", {}) or {}).get("mean"),
                "passed_all": b.get("passed_all"), "code_hash": b.get("code_hash"),
            },
            "leaderboard": sorted(
                [{"name": r.get("name"), "generation": r.get("generation"),
                  "mean": (r.get("fitness", {}) or {}).get("mean"), "passed_all": r.get("passed_all")}
                 for r in self.records],
                key=lambda x: x["mean"] or 0.0, reverse=True),
        }

    # -- persistence ----------------------------------------------------------
    def to_dict(self) -> dict:
        return {"eval_set_version": self.eval_set_version, "records": self.records,
                "rejects": self.rejects, "summary": self.summary()}

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str) -> "Registry":
        p = Path(path)
        reg = cls(path)
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            reg.records = data.get("records", [])
            reg.rejects = data.get("rejects", [])
            reg.eval_set_version = data.get("eval_set_version", reg.eval_set_version)
        return reg
