"""
taste-critic gate (#2) — TDD. Deterministic FLOOR over NativeReel data (video "AI-tell" from the video-taste
skill) + an injected LLM-vision JUDGE (degrades to floor when absent/failing, like the compliance judge).
Floor is fully unit-tested here; the judge is dependency-injected so tests use a fake (0 tokens).
"""
from pixelle_video.services.taste_critic import taste_floor, review_taste

# a clean NativeReel-shaped video: >=30s, varied transitions + durations, clean Vietnamese captions, real arc
CLEAN = {
    "bgm": "bgm.mp3", "bottle": "aloe_bottle.png",
    "beats": [
        {"type": "footageCaption", "dur": 150, "transitionIn": "fade_black",
         "headline": [{"t": "Da sạch mà vẫn mềm mại"}]},
        {"type": "footageCaption", "dur": 210, "transitionIn": "slide",
         "headline": [{"t": "Tẩy trang nhẹ nhàng mỗi ngày"}]},
        {"type": "footageCaption", "dur": 180, "transitionIn": "zoom",
         "headline": [{"t": "Cấp ẩm tức thì cho da"}]},
        {"type": "trust", "dur": 168, "transitionIn": "wipe", "stickerText": "Cam kết",
         "cardTitle": "Eveline", "cardSub": "Thương hiệu được nhiều người tin dùng"},
        {"type": "cta", "dur": 228, "transitionIn": "fade_black", "urgency": "Thử ngay hôm nay",
         "button": "Thêm vào giỏ", "pills": ["Chính hãng", "Freeship"]},
    ],  # (150+210+180+168+228)/30 = 31.2s
}


def _with_beats(beats):
    return {**CLEAN, "beats": beats}


def test_clean_video_passes_floor():
    r = taste_floor(CLEAN)
    assert r["ok"] is True and r["hard_fail"] is False
    assert not [i for i in r["issues"] if i["severity"] == "hard"]


def test_short_video_hard_fails():
    short = [{**b, "dur": 60} for b in CLEAN["beats"]]  # 5*60/30 = 10s < 30s
    r = taste_floor(_with_beats(short))
    assert r["ok"] is False and r["hard_fail"] is True
    assert any(i["code"] == "duration" and i["severity"] == "hard" for i in r["issues"])


def test_foreign_script_hard_fails():
    beats = [{**CLEAN["beats"][0], "headline": [{"t": "Da mềm mại 촉촉"}]}] + CLEAN["beats"][1:]
    r = taste_floor(_with_beats(beats))
    assert r["ok"] is False
    assert any(i["code"] == "foreign_script" and i["severity"] == "hard" for i in r["issues"])


def test_uniform_transitions_flagged_soft():
    beats = [{**b, "transitionIn": "dissolve"} for b in CLEAN["beats"]]
    r = taste_floor(_with_beats(beats))
    assert r["ok"] is True  # soft, doesn't block
    assert any(i["code"] == "transition_monotony" for i in r["issues"])


def test_long_caption_flagged_soft():
    beats = [{**CLEAN["beats"][0],
              "headline": [{"t": "Đây là một câu caption rất dài vượt quá mười hai từ cho phép chắc chắn"}]}] + CLEAN["beats"][1:]
    r = taste_floor(_with_beats(beats))
    assert any(i["code"] == "caption_length" for i in r["issues"])


def test_superlative_flagged_soft():
    beats = [{**CLEAN["beats"][0], "headline": [{"t": "Kem tốt nhất số 1"}]}] + CLEAN["beats"][1:]
    r = taste_floor(_with_beats(beats))
    assert any(i["code"] == "superlative" for i in r["issues"])


def test_duplicate_captions_flagged_soft():
    dup = {"type": "footageCaption", "dur": 180, "transitionIn": "cut",
           "headline": [{"t": "Da sạch mà vẫn mềm mại"}]}  # same as beat 0
    r = taste_floor(_with_beats(CLEAN["beats"] + [dup]))
    assert any(i["code"] == "duplicate_caption" for i in r["issues"])


# --- review_taste: floor + injected vision judge (degrade when absent/failing) ---
def test_review_degrades_without_judge():
    r = review_taste(CLEAN, judge=None)
    assert r["judge_attempted"] is False and r["ok"] is True


def test_review_with_fake_vision_judge():
    fake = lambda frames: {"score": 0.9, "issues": []}
    r = review_taste(CLEAN, judge=fake, frames=["frame1.png"])
    assert r["judge_attempted"] is True and r["ok"] is True and r["score"] == 0.9


def test_review_judge_exception_degrades_not_crash():
    def boom(frames):
        raise RuntimeError("vision api down")
    r = review_taste(CLEAN, judge=boom, frames=["frame1.png"])
    assert r["judge_attempted"] is True and r["ok"] is True  # degraded to floor, no crash
