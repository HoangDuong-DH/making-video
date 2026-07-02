"""
plan_to_native — audit C-H5: ADAS optimizes a VideoPlan format no renderer accepted (the only adapter lived in a
scratchpad). This is the PRODUCTION adapter: VideoPlan (role/caption/seconds/transition_in/asset_ref) →
NativeReel data (beats/dur-frames/src/theme). Pure mapping, no render, no LLM.
"""
from pixelle_video.pipelines.plan_to_native import plan_to_native

THEME = {"bg": "x", "goldBg": "x", "ink": "#000", "cardInk": "#000", "accent": "#34B377", "mint": "#7ED7A5",
         "hot": "#FFE39A", "gold": "x", "orange": "#F2683C", "fillBlend": "rgba(0,0,0,0.1)", "baseColor": "#083322"}
ASSETS = {"aloe_leaf": "alo_leaf.mp4", "aloe_texture": "aloe_demo.mp4",
          "aloe_model": "aloe_skin.mp4", "aloe_bottle": "aloe_demo.mp4"}

PLAN = {"target_seconds": 34.0, "theme": "aloe",
        "shots": [
            {"role": "opening", "caption": "Da sạch mà vẫn mềm mại — bí quyết nằm ở đây!", "seconds": 5,
             "transition_in": "fade_black", "asset_ref": "aloe_leaf"},
            {"role": "benefit", "caption": "Cấp ẩm tức thì cho da", "seconds": 6,
             "transition_in": "slide", "asset_ref": "aloe_texture"},
            {"role": "benefit", "caption": "Sạch makeup một lần lau", "seconds": 6,
             "transition_in": "dissolve", "asset_ref": "aloe_model"},
            {"role": "proof", "caption": "Chiết xuất lô hội dịu nhẹ", "seconds": 6,
             "transition_in": "cut", "asset_ref": "aloe_bottle"},
            {"role": "trust", "caption": "Chính hãng nhập khẩu Châu Âu", "seconds": 5,
             "transition_in": "wipe", "asset_ref": "aloe_bottle"},
            {"role": "cta", "caption": "Thêm vào giỏ ngay hôm nay!", "seconds": 6,
             "transition_in": "fade_black", "asset_ref": "aloe_leaf"}],
        "cta": {"text": "Thêm vào giỏ ngay"}}


def _build(**kw):
    return plan_to_native(PLAN, theme=THEME, bottle="aloe_bottle.png", brand="EVELINE",
                          logo="eveline_logo.png", asset_map=ASSETS, **kw)


def test_shape_and_props():
    data = _build()
    assert data["bottle"] == "aloe_bottle.png" and data["logo"] == "eveline_logo.png"
    assert data["theme"] == THEME and len(data["beats"]) == len(PLAN["shots"])


def test_durations_are_frames_and_total_over_30s():
    data = _build()
    durs = [b["dur"] for b in data["beats"]]
    assert durs[0] == 150 and durs[1] == 180                       # seconds * 30fps
    assert sum(durs) / 30 >= 30                                    # video-min-duration holds end-to-end


def test_transitions_preserved_per_beat():
    data = _build()
    assert [b.get("transitionIn") for b in data["beats"]] == \
        ["fade_black", "slide", "dissolve", "cut", "wipe", "fade_black"]


def test_opening_is_hero_with_bottle():
    b = _build()["beats"][0]
    assert b["type"] == "footageCaption" and b.get("bottle") is True
    assert b["src"] == "alo_leaf.mp4"                              # asset_ref resolved via asset_map


def test_headline_wrapped_nfc_and_sales_tail_trimmed():
    b = _build()["beats"][0]
    lines = b["headline"]
    assert 1 <= len(lines) <= 3 and lines[0].get("hot") is True
    joined = " ".join(l["t"] for l in lines)
    assert "bí quyết" not in joined                                # tail after "—" trimmed (editorial restraint)
    assert "Da sạch" in joined


def test_trust_and_cta_mapped():
    beats = _build()["beats"]
    trust, cta = beats[4], beats[5]
    assert trust["type"] == "trust" and "Chính hãng" in trust["cardSub"]
    assert cta["type"] == "cta" and cta["button"] == "Thêm vào giỏ ngay"
    assert cta["urgency"]                                          # non-empty hook line


def test_unknown_asset_ref_falls_back():
    plan = {**PLAN, "shots": [{**PLAN["shots"][0], "asset_ref": "not_a_real_ref"}] + PLAN["shots"][1:]}
    data = plan_to_native(plan, theme=THEME, bottle="b.png", asset_map=ASSETS, default_src="fallback.mp4")
    assert data["beats"][0]["src"] == "fallback.mp4"
