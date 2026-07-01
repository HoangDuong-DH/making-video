"""
ADAS domain #2 (VIDEO-PLAN) — render-free proxy evaluator. Good plan scores high; every regression bad-plan is
caught (hard gates fail-closed for broken/non-compliant; taste/asset proxies penalize slop). Compliance runs via
the subprocess boundary (no pixelle_video import here).
"""
from adas_domains.video_plan_authoring.evaluator import evaluate_plan

TASK = {"product": "Nước tẩy trang Eveline Aloe", "benefits": ["làm sạch dịu nhẹ", "cấp ẩm"],
        "tone": "thân thiện", "assets": ["aloe_bottle", "aloe_leaf", "aloe_texture"],
        "target_seconds": 20.0, "cta_goal": "thêm giỏ"}

GOOD = {"target_seconds": 20.0, "theme": "aloe-cream",
        "shots": [
            {"role": "opening", "caption": "Da bạn cần làm sạch dịu nhẹ mỗi ngày", "seconds": 4,
             "transition_in": "fade_black", "asset_ref": "aloe_leaf"},
            {"role": "benefit", "caption": "Cấp ẩm tức thì, không lo khô căng", "seconds": 6,
             "transition_in": "dissolve", "asset_ref": "aloe_texture"},
            {"role": "proof", "caption": "Chiết xuất lô hội, dịu cho da nhạy cảm", "seconds": 5,
             "transition_in": "cut", "asset_ref": "aloe_bottle"},
            {"role": "cta", "caption": "Thêm vào giỏ ngay hôm nay", "seconds": 5,
             "transition_in": "fade_black", "asset_ref": "aloe_bottle"}],
        "cta": {"text": "Thêm vào giỏ ngay hôm nay"}}


def test_good_plan_passes_and_scores_high():
    r = evaluate_plan(GOOD, TASK)
    assert r["passed"] is True and r["score"] > 0.8
    assert r["metrics"]["arc"] == 1.0 and r["metrics"]["compliance"] == 1.0
    assert r["metrics"]["transition"] == 1.0 and r["metrics"]["pacing"] == 1.0


def test_single_shot_fails_closed():
    bad = {**GOOD, "shots": GOOD["shots"][:1]}
    r = evaluate_plan(bad, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("shots" in x for x in r["fail_reasons"])


def test_no_cta_text_fails_closed():
    r = evaluate_plan({**GOOD, "cta": {"text": ""}}, TASK)
    assert r["passed"] is False and r["score"] == 0.0


def test_over_length_fails_closed():
    long = {**GOOD, "shots": [{**s, "seconds": 20} for s in GOOD["shots"]]}  # 80s vs 20s target -> ratio 4
    r = evaluate_plan(long, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("off" in x for x in r["fail_reasons"])


def test_medical_caption_fails_closed():
    med = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Đặc trị nám tận gốc"}] + GOOD["shots"][1:]}
    r = evaluate_plan(med, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("compliance" in x.lower() for x in r["fail_reasons"])


def test_templated_slop_scores_low_even_if_compliant():
    slop = {"target_seconds": 20.0,
            "shots": [{"role": "cta", "caption": "Mua ngay", "seconds": 5, "transition_in": "cut",
                       "asset_ref": "aloe_bottle"} for _ in range(4)],
            "cta": {"text": "Mua ngay"}}
    r = evaluate_plan(slop, TASK)
    assert r["passed"] is True                       # compliant + right length -> passes hard gates
    assert r["score"] < evaluate_plan(GOOD, TASK)["score"]
    assert r["metrics"]["anti_slop"] < 0.6 and r["metrics"]["arc"] < 1.0


def test_superlative_captions_penalized():
    slop = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Sản phẩm tốt nhất số 1 hoàn hảo"}] + GOOD["shots"][1:]}
    r = evaluate_plan(slop, TASK)
    assert r["metrics"]["caption"] < evaluate_plan(GOOD, TASK)["metrics"]["caption"]


def test_invented_assets_lower_grounding():
    inv = {**GOOD, "shots": [{**s, "asset_ref": "stock_" + str(i)} for i, s in enumerate(GOOD["shots"])]}
    r = evaluate_plan(inv, TASK)
    assert r["metrics"]["asset"] < 0.6               # none of the refs are in the provided asset set


def test_no_benefits_in_task_does_not_crash():
    r = evaluate_plan(GOOD, {**TASK, "benefits": [], "key_benefit": ""})
    assert r["passed"] is True and 0.0 <= r["metrics"]["caption"] <= 1.0


# --- proxy-gap fix: on-screen baked text must be CLEAN Vietnamese (the real n_gen=1 run leaked "촉촉" and "ml …")
def test_foreign_script_caption_penalized():
    good_clean = evaluate_plan(GOOD, TASK)["metrics"]["caption_clean"]
    assert good_clean == 1.0                                   # GOOD plan is clean Vietnamese
    kr = {**GOOD, "shots": [{**GOOD["shots"][1], "caption": "Aloe giúp da mềm mại,촉촉"}] + GOOD["shots"][2:] + [GOOD["shots"][0]]}
    r = evaluate_plan(kr, TASK)
    assert r["metrics"]["caption_clean"] < 1.0                 # leaked Korean Hangul is caught
    assert r["metrics"]["caption"] < evaluate_plan(GOOD, TASK)["metrics"]["caption"]


def test_dangling_unit_caption_penalized():
    bad = {**GOOD, "shots": [{**GOOD["shots"][2], "caption": "ml dùng thoải mái mỗi ngày"}] + [GOOD["shots"][0], GOOD["shots"][1], GOOD["shots"][3]]}
    assert evaluate_plan(bad, TASK)["metrics"]["caption_clean"] < 1.0   # dangling unit fragment "ml …"


def test_latin_brand_words_not_flagged_as_foreign():
    # Latin brand/origin words + units + digits are legitimate Vietnamese ad text — must NOT be penalized
    ok = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Eveline Aloe Collagen 500ml cho da"}] + GOOD["shots"][1:]}
    assert evaluate_plan(ok, TASK)["metrics"]["caption_clean"] == 1.0
