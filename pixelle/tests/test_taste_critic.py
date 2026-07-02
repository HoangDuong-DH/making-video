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


# --- fixes from adversarial code review (superpowers receiving-code-review) ---

def test_foreign_script_caught_in_all_beat_text_surfaces():  # H1 — not just headline
    beats = [
        {"type": "cta", "dur": 300, "pills": ["Chính hãng 촉"]},
        {"type": "valueCards", "dur": 300, "cards": [{"n": "3", "s": "Bước 촉", "c": "#fff"}], "subSticker": "phụ 촉"},
        {"type": "steps", "dur": 300, "steps": [{"tag": "01", "t": "Bước 촉 đầu"}]},
    ]
    r = taste_floor(_with_beats(beats))
    assert any(i["code"] == "foreign_script" and i["severity"] == "hard" for i in r["issues"])


def test_superlative_caught_in_pills():  # H1 — pills were invisible before
    r = taste_floor(_with_beats([{"type": "cta", "dur": 950, "pills": ["Kem tốt nhất bạn từng thử"]}]))
    assert any(i["code"] == "superlative" for i in r["issues"])


def test_card_color_hex_not_flagged():  # H1 — must not extract the `c` color field as a caption
    r = taste_floor(_with_beats([{"type": "valueCards", "dur": 950, "cards": [{"n": "3", "s": "Sạch sâu", "c": "#0C4A31"}]}]))
    assert r["ok"] is True and not any(i["code"] == "foreign_script" for i in r["issues"])


def test_nonstring_headline_does_not_crash():  # H2
    r = taste_floor({"beats": [{"dur": 950, "headline": [{"t": 123}]}]})
    assert isinstance(r, dict) and "ok" in r  # no TypeError


def test_string_headline_item_extracted():  # L3
    r = taste_floor({"beats": [{"dur": 950, "headline": ["Da sạch 촉"]}]})
    assert any(i["code"] == "foreign_script" for i in r["issues"])


def test_negative_dur_clamped_not_false_fail():  # M1 — a stray negative beat must not drag a >=30s video under
    r = taste_floor({"beats": [{"dur": 800}, {"dur": 800}, {"dur": -800}]})  # real footage 1600f=53s
    assert not any(i["code"] == "duration" and i["severity"] == "hard" for i in r["issues"])


def test_no_transition_monotony_when_transitions_absent():  # M2 — unknown != uniform
    beats = [{"type": "footageCaption", "dur": 300, "headline": [{"t": "a"}]},
             {"type": "footageCaption", "dur": 320, "headline": [{"t": "b"}]},
             {"type": "cta", "dur": 320, "urgency": "c"}]  # no transitionIn anywhere
    r = taste_floor(_with_beats(beats))
    assert not any(i["code"] == "transition_monotony" for i in r["issues"])


def test_superlative_no_false_positive_on_larger_number():  # M3 — word boundary
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "Sản phẩm số 12 trong bộ sưu tập"}]}] + CLEAN["beats"][1:]))
    assert not any(i["code"] == "superlative" for i in r["issues"])


def test_repeated_short_brand_label_not_flagged_duplicate():  # L2
    beats = [{"type": "trust", "dur": 470, "cardTitle": "Eveline"},
             {"type": "cta", "dur": 460, "cardTitle": "Eveline", "button": "Mua ngay"}]
    r = taste_floor(_with_beats(beats))
    assert not any(i["code"] == "duplicate_caption" for i in r["issues"])


def test_score_zero_when_floor_hard_fails_even_if_judge_high():  # M4
    short = {"beats": [{"dur": 60, "headline": [{"t": "a"}]}]}  # <30s hard fail
    r = review_taste(short, judge=lambda f: {"score": 0.95}, frames=["f.png"])
    assert r["ok"] is False and r["score"] == 0.0


def test_em_dash_abuse_flagged_soft():  # spec §2 — multiple em-dashes in one line
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "Da sạch — mềm — mượt"}]}] + CLEAN["beats"][1:]))
    assert any(i["code"] == "em_dash" for i in r["issues"])


def test_single_em_dash_not_flagged():  # a lone em-dash is normal (Aloe v3 uses it)
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "Eveline — thương hiệu tin dùng"}]}] + CLEAN["beats"][1:]))
    assert not any(i["code"] == "em_dash" for i in r["issues"])


def test_fragile_glyph_flagged():  # font renders Ẫ (U+1EAA) with a dropped mark in caps — flag BEFORE render
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "TẨY TRANG XONG VẪN…"}]}] + CLEAN["beats"][1:]))
    assert any(i["code"] == "fragile_glyph" for i in r["issues"])


def test_no_fragile_glyph_on_clean_headline():
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "DA KHÓ CHỊU?"}]}] + CLEAN["beats"][1:]))
    assert not any(i["code"] == "fragile_glyph" for i in r["issues"])


def test_fragile_glyph_circumflex_above_mark_flagged():  # serum evidence: Ấ (THẤM→THÂM), Ế (THIẾU→THIÊU)
    for head in ("THẤM NHANH", "THIẾU SỨC"):
        r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": head}]}] + CLEAN["beats"][1:]))
        assert any(i["code"] == "fragile_glyph" for i in r["issues"]), head


def test_tuyet_voi_superlative_flagged():  # audit C-M1: align superlative list with the ADAS evaluator
    r = taste_floor(_with_beats([{**CLEAN["beats"][0], "headline": [{"t": "Cảm giác tuyệt vời cho da"}]}] + CLEAN["beats"][1:]))
    assert any(i["code"] == "superlative" for i in r["issues"])


def test_transition_unset_flagged():  # audit C-H3: the REAL monotony case = nobody authored transitions at all
    beats = [{"type": "footageCaption", "dur": 300, "headline": [{"t": "Mở đầu nhẹ nhàng"}]},
             {"type": "footageCaption", "dur": 320, "headline": [{"t": "Cấp ẩm tức thì"}]},
             {"type": "cta", "dur": 330, "urgency": "Mua ngay hôm nay"}]  # no transitionIn anywhere
    r = taste_floor(_with_beats(beats))
    assert any(i["code"] == "transition_unset" for i in r["issues"])


def test_transition_unset_not_flagged_when_authored():
    r = taste_floor(CLEAN)  # CLEAN sets transitionIn on every beat
    assert not any(i["code"] == "transition_unset" for i in r["issues"])
