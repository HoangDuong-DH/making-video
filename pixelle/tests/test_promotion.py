"""
ADAS #3 (safe self-evolve) — promotion is HUMAN-GATED and STORES-ONLY. propose_promotion surfaces the best passed
candidate; promote() writes NOTHING unless approved is EXACTLY True, and even then only appends a JSONL record to
promotions_path — it NEVER deploys, edits a production file, or touches anything else. Offline; no pixelle_video.
"""
import inspect
import json
import re

from adas_domains.koc_authoring.registry import Registry
from adas_domains.video_plan_authoring import promotion as promotion_mod
from adas_domains.video_plan_authoring.promotion import propose_promotion, promote


def _rec(name, mean, passed_all, code="def forward(self, t):\n    return {}\n"):
    return {"name": name, "code": code, "generation": 1, "passed_all": passed_all,
            "fitness": {"mean": mean}, "mean_score": mean, "per_task": [], "n_tasks": 1}


def _registry_with_candidates():
    reg = Registry()
    reg.add(_rec("weak_passed", 0.55, True))
    reg.add(_rec("strong_passed", 0.82, True))          # <- the best PASSED candidate
    reg.add(_rec("failed_but_high", 0.99, False))       # higher mean but did not pass -> not eligible
    return reg


def test_propose_promotion_picks_highest_passed(tmp_path):
    reg = _registry_with_candidates()
    cand = propose_promotion(reg)
    assert cand is not None
    assert cand["name"] == "strong_passed"              # highest MEAN among passed_all candidates
    assert cand["passed_all"] is True


def test_propose_promotion_none_when_nothing_passed():
    reg = Registry()
    reg.add(_rec("f1", 0.9, False))
    reg.add(_rec("f2", 0.7, False))
    assert propose_promotion(reg) is None               # nothing passed -> nothing to propose


def test_propose_promotion_empty_registry():
    assert propose_promotion(Registry()) is None


def test_promote_refuses_without_explicit_approval(tmp_path):
    """approved is not exactly True -> refuse and write NOTHING."""
    cand = _rec("strong_passed", 0.82, True)
    promotions = tmp_path / "promotions.jsonl"
    for bad in (False, None, 1, "yes", "true"):         # truthy-but-not-True must ALSO be refused
        res = promote(cand, approved=bad, promotions_path=str(promotions))
        assert res["promoted"] is False
        assert res["reason"] == "requires human approval"
    assert not promotions.exists()                      # nothing written on any refusal


def test_promote_appends_one_record_when_approved(tmp_path):
    cand = _rec("strong_passed", 0.82, True)
    promotions = tmp_path / "promotions.jsonl"
    res = promote(cand, approved=True, promotions_path=str(promotions))
    assert res["promoted"] is True
    lines = [l for l in promotions.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert rec["name"] == "strong_passed"
    assert rec["mean_score"] == 0.82
    assert rec["code_hash"]                               # code_hash recorded
    assert rec["ts"] is None                              # deterministic: no wall-clock timestamp


def test_promote_appends_do_not_overwrite(tmp_path):
    promotions = tmp_path / "promotions.jsonl"
    promote(_rec("a", 0.7, True), approved=True, promotions_path=str(promotions))
    promote(_rec("b", 0.8, True), approved=True, promotions_path=str(promotions))
    lines = [l for l in promotions.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 2                                # append-only, second did not clobber the first


def test_promote_writes_nowhere_but_promotions_path(tmp_path):
    """Approved promote touches ONLY promotions_path — no stray sibling files created."""
    d = tmp_path / "gate"
    d.mkdir()
    promotions = d / "promotions.jsonl"
    promote(_rec("strong", 0.82, True), approved=True, promotions_path=str(promotions))
    assert [p.name for p in d.iterdir()] == ["promotions.jsonl"]


def test_isolation_no_pixelle_video_import():
    # imports only — a docstring mention is fine
    assert not re.search(r"^\s*(from|import)\s+pixelle_video", inspect.getsource(promotion_mod), re.M)
