"""
ADAS domain #2 (VIDEO-PLAN) — render-free proxy evaluator. Good plan scores high; every regression bad-plan is
caught. Audit C-H4 fixes covered: the BRIEF's target_seconds is the reference (never the plan's self-declared
one), absolute >=30s floor (video-min-duration), foreign-script is a HARD gate (aligned with the production
taste floor), fragile glyphs (Ẫ/Ỉ) are flagged. Compliance runs via the subprocess boundary.
"""
from adas_domains.video_plan_authoring.evaluator import evaluate_plan

TASK = {"product": "Nước tẩy trang Eveline Aloe", "benefits": ["làm sạch dịu nhẹ", "cấp ẩm"],
        "tone": "thân thiện", "assets": ["aloe_bottle", "aloe_leaf", "aloe_texture", "aloe_model"],
        "target_seconds": 34.0, "cta_goal": "thêm giỏ"}

GOOD = {"target_seconds": 34.0, "theme": "aloe-cream",
        "shots": [
            {"role": "opening", "caption": "Da bạn cần làm sạch dịu nhẹ mỗi ngày", "seconds": 4.5,
             "transition_in": "fade_black", "asset_ref": "aloe_leaf"},
            {"role": "benefit", "caption": "Cấp ẩm tức thì, không lo khô căng", "seconds": 5,
             "transition_in": "slide", "asset_ref": "aloe_texture"},
            {"role": "benefit", "caption": "Sạch makeup chỉ một lần lau", "seconds": 5,
             "transition_in": "dissolve", "asset_ref": "aloe_model"},
            {"role": "ingredient", "caption": "Lô hội và collagen nuôi da mềm", "seconds": 4.5,
             "transition_in": "zoom", "asset_ref": "aloe_texture"},
            {"role": "proof", "caption": "Chiết xuất lô hội, dịu cho da nhạy cảm", "seconds": 5,
             "transition_in": "cut", "asset_ref": "aloe_bottle"},
            {"role": "trust", "caption": "Chính hãng nhập khẩu Châu Âu", "seconds": 5,
             "transition_in": "wipe", "asset_ref": "aloe_bottle"},
            {"role": "cta", "caption": "Thêm vào giỏ ngay hôm nay", "seconds": 5,
             "transition_in": "fade_black", "asset_ref": "aloe_leaf"}],
        "cta": {"text": "Thêm vào giỏ ngay hôm nay"}}   # 7 shots · 34.0s == brief target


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


def test_under_30s_fails_closed_even_if_plan_declares_matching_target():
    # audit C-H4: a plan self-declaring target 20s with 20s of shots used to sail through — now the 30s floor holds
    short = {**GOOD, "target_seconds": 20.0,
             "shots": [{**s, "seconds": round(s["seconds"] * 20 / 34, 2)} for s in GOOD["shots"]]}
    r = evaluate_plan(short, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("30" in x for x in r["fail_reasons"])


def test_brief_target_overrides_plan_self_declared_target():
    # 34s of shots, brief target 34 — but the plan LIES that its target is 10s. Old code: ratio 3.4 → hard fail.
    # New code trusts the BRIEF: ratio 1.0 → passes.
    liar = {**GOOD, "target_seconds": 10.0}
    r = evaluate_plan(liar, TASK)
    assert r["passed"] is True


def test_over_length_fails_closed():
    long = {**GOOD, "shots": [{**s, "seconds": 20} for s in GOOD["shots"]]}  # 140s vs 34s -> ratio ~4.1
    r = evaluate_plan(long, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("off" in x for x in r["fail_reasons"])


def test_medical_caption_fails_closed():
    med = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Đặc trị nám tận gốc"}] + GOOD["shots"][1:]}
    r = evaluate_plan(med, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("compliance" in x.lower() for x in r["fail_reasons"])


def test_foreign_script_is_a_hard_gate():
    # audit C-M1: was a soft -0.6; production taste floor hard-fails it → the gates must agree
    kr = {**GOOD, "shots": [{**GOOD["shots"][1], "caption": "Aloe giúp da mềm mại,촉촉"}] + GOOD["shots"][:1] + GOOD["shots"][2:]}
    r = evaluate_plan(kr, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("script" in x for x in r["fail_reasons"])


def test_fragile_glyph_penalized_soft():
    # UPPERCASE Ẫ renders with a dropped mark (font gap) — flagged so the author rewords BEFORE render.
    # Lowercase "vẫn/chỉ" renders fine and must NOT be flagged (everyday Vietnamese).
    fr = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "TẨY TRANG XONG VẪN MỀM"}] + GOOD["shots"][1:]}
    r = evaluate_plan(fr, TASK)
    assert r["passed"] is True
    assert r["metrics"]["caption_clean"] < 1.0
    lower = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Tẩy trang xong da vẫn mềm"}] + GOOD["shots"][1:]}
    assert evaluate_plan(lower, TASK)["metrics"]["caption_clean"] == 1.0


def test_dangling_unit_caption_penalized():
    bad = {**GOOD, "shots": [{**GOOD["shots"][4], "caption": "ml dùng thoải mái mỗi ngày"}]
           + [s for i, s in enumerate(GOOD["shots"]) if i != 4]}
    assert evaluate_plan(bad, TASK)["metrics"]["caption_clean"] < 1.0


def test_latin_brand_words_not_flagged():
    ok = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Eveline Aloe Collagen 500ml cho da"}] + GOOD["shots"][1:]}
    assert evaluate_plan(ok, TASK)["metrics"]["caption_clean"] == 1.0


def test_templated_slop_scores_low_even_if_compliant():
    slop = {"target_seconds": 34.0,
            "shots": [{"role": "cta", "caption": "Mua ngay", "seconds": 5, "transition_in": "cut",
                       "asset_ref": "aloe_bottle"} for _ in range(7)],   # 35s, uniform everything
            "cta": {"text": "Mua ngay"}}
    r = evaluate_plan(slop, TASK)
    assert r["passed"] is True                       # compliant + right length -> passes hard gates
    assert r["score"] < evaluate_plan(GOOD, TASK)["score"]
    assert r["metrics"]["anti_slop"] < 0.6 and r["metrics"]["arc"] < 1.0


def test_superlative_captions_penalized():
    slop = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Sản phẩm tốt nhất số 1 hoàn hảo"}] + GOOD["shots"][1:]}
    r = evaluate_plan(slop, TASK)
    assert r["metrics"]["caption"] < evaluate_plan(GOOD, TASK)["metrics"]["caption"]


def test_so_12_not_a_superlative_false_positive():
    # audit C-M1: substring matching flagged "số 1" inside "số 12" — word-boundary must not.
    # Twin plans differing ONLY in the digit: "số 12" (benign) vs "số 1" (superlative) — the latter scores lower.
    benign = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Combo số 12 đầy đủ cho da"}] + GOOD["shots"][1:]}
    slop = {**GOOD, "shots": [{**GOOD["shots"][0], "caption": "Combo số 1 đầy đủ cho da"}] + GOOD["shots"][1:]}
    assert evaluate_plan(slop, TASK)["metrics"]["caption"] < evaluate_plan(benign, TASK)["metrics"]["caption"]


def test_invented_assets_lower_grounding():
    inv = {**GOOD, "shots": [{**s, "asset_ref": "stock_" + str(i)} for i, s in enumerate(GOOD["shots"])]}
    r = evaluate_plan(inv, TASK)
    assert r["metrics"]["asset"] < 0.6


def test_no_benefits_or_brief_target_does_not_crash():
    r = evaluate_plan(GOOD, {**TASK, "benefits": [], "key_benefit": "", "target_seconds": None})
    assert r["passed"] is True and 0.0 <= r["metrics"]["caption"] <= 1.0
