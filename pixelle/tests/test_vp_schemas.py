"""ADAS domain #2 (VIDEO-PLAN) — schema shape validation."""
from adas_domains.video_plan_authoring.schemas import validate_plan

GOOD = {"target_seconds": 20.0, "theme": "aloe-cream",
        "shots": [{"role": "opening", "caption": "Da cần làm sạch dịu nhẹ", "seconds": 4, "transition_in": "fade_black"},
                  {"role": "benefit", "caption": "Cấp ẩm tức thì", "seconds": 6, "transition_in": "dissolve"},
                  {"role": "cta", "caption": "Thêm vào giỏ", "seconds": 5, "transition_in": "fade_black"}],
        "cta": {"text": "Thêm vào giỏ ngay"}}


def test_good_plan_valid():
    r = validate_plan(GOOD)
    assert r["ok"] is True and len(r["output"]["shots"]) == 3


def test_empty_shots_invalid():
    assert validate_plan({**GOOD, "shots": []})["ok"] is False


def test_empty_cta_text_invalid():
    assert validate_plan({**GOOD, "cta": {"text": "  "}})["ok"] is False


def test_shot_missing_caption_invalid():
    bad = {**GOOD, "shots": [{"role": "opening", "seconds": 4}]}
    assert validate_plan(bad)["ok"] is False


def test_nonpositive_seconds_invalid():
    bad = {**GOOD, "shots": [{"role": "x", "caption": "y", "seconds": 0}]}
    assert validate_plan(bad)["ok"] is False


def test_nonpositive_target_invalid():
    assert validate_plan({**GOOD, "target_seconds": 0})["ok"] is False
