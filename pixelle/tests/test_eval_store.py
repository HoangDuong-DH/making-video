"""
ADAS #3 (safe self-evolve) — foundation: capture REAL project outcomes as an eval-set so ADAS learns from
shipped work (incl. the human's rating, e.g. the Aloe 4/10) instead of toy data. Offline, JSONL, human-gated.
No pixelle_video import (isolation).
"""
import inspect
import re

from adas_domains.video_plan_authoring.eval_store import (
    record_outcome, load_eval_set, to_tasks, split_by_rating,
)

BRIEF = {"product": "Nước tẩy trang Eveline Aloe", "benefits": ["làm sạch dịu nhẹ", "cấp ẩm"],
         "tone": "thân thiện", "assets": ["aloe_bottle"], "target_seconds": 34.0, "cta_goal": "thêm giỏ"}


def test_record_and_load_roundtrip(tmp_path):
    p = str(tmp_path / "eval.jsonl")
    record_outcome(p, product="Aloe v3", brief=BRIEF, human_rating=4,
                   human_notes="template AI-slop, chữ HOA đè, chai PNG nổi", taste_issues=["template"], ts="2026-07-01")
    recs = load_eval_set(p)
    assert len(recs) == 1
    assert recs[0]["human_rating"] == 4 and recs[0]["brief"]["product"].startswith("Nước")
    assert recs[0]["human_notes"] and recs[0]["ts"] == "2026-07-01"


def test_record_appends(tmp_path):
    p = str(tmp_path / "e.jsonl")
    record_outcome(p, product="A", brief=BRIEF, human_rating=4)
    record_outcome(p, product="B", brief=BRIEF, human_rating=8)
    assert len(load_eval_set(p)) == 2


def test_to_tasks_extracts_briefs(tmp_path):
    p = str(tmp_path / "e.jsonl")
    record_outcome(p, product="A", brief=BRIEF, human_rating=8)
    tasks = to_tasks(load_eval_set(p))
    assert tasks and tasks[0]["product"] == BRIEF["product"] and tasks[0]["target_seconds"] == 34.0


def test_split_by_rating(tmp_path):
    p = str(tmp_path / "e.jsonl")
    record_outcome(p, product="lo", brief=BRIEF, human_rating=4)
    record_outcome(p, product="hi", brief=BRIEF, human_rating=9)
    record_outcome(p, product="none", brief=BRIEF)
    s = split_by_rating(load_eval_set(p), threshold=7.0)
    assert len(s["positive"]) == 1 and len(s["negative"]) == 1 and len(s["unrated"]) == 1


def test_load_missing_returns_empty(tmp_path):
    assert load_eval_set(str(tmp_path / "nope.jsonl")) == []


def test_corrupt_line_skipped_not_crash(tmp_path):
    p = tmp_path / "e.jsonl"
    record_outcome(str(p), product="ok", brief=BRIEF, human_rating=8)
    with open(p, "a", encoding="utf-8") as f:
        f.write("{ this is not valid json\n")
    recs = load_eval_set(str(p))          # must skip the bad line, keep the good one
    assert len(recs) == 1 and recs[0]["product"] == "ok"


def test_isolation_no_pixelle_video_import():
    import adas_domains.video_plan_authoring.eval_store as m
    # the invariant is "no IMPORT of pixelle_video" — a docstring mention is fine (avoid the crude grep false-positive)
    assert not re.search(r"^\s*(from|import)\s+pixelle_video", inspect.getsource(m), re.M)
