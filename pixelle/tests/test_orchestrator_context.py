from pathlib import Path

from pixelle_video.orchestrator.context import build_product_context_capsule


ROOT = Path(__file__).resolve().parents[2]


def test_context_capsule_reuses_existing_contract_for_product_video():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert capsule.task_intent == "product_video_from_listing"
    assert capsule.product_context["id"] == "snail_serum"
    assert capsule.product_context["display_name"] == "Serum Ốc Sên Beauty Visage"
    assert capsule.product_context["listing_visual_identity"]["palette"] == [
        "cream",
        "navy",
        "gold",
    ]
    assert capsule.product_context["listing_text"]


def test_context_capsule_includes_asset_gap_evidence_without_rendering():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert "snail_product_cutout" in capsule.assets
    assert capsule.product_context["asset_gap"]["missing_required_asset_ids"] == []
    assert capsule.product_context["asset_gap"]["paid_generatable_asset_ids"] == [
        "snail_native_koc_footage"
    ]
    assert capsule.product_context["asset_gap"]["generatable_asset_ids"] == ["snail_final_vo"]


def test_context_capsule_includes_category_profile():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    assert capsule.product_context["category_profile"]["id"] == "cosmetics_vn"
    assert capsule.product_context["category_profile"]["compliance_domain"] == "cosmetics_vn"


def test_quality_bar_is_derived_from_product_identity():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert capsule.product_context["display_name"] in capsule.quality_bar["video_read"]
    assert "cream/navy/gold" in capsule.quality_bar["video_read"]
    assert capsule.product_context["listing_visual_identity"]["tone"] in capsule.quality_bar["video_read"]
