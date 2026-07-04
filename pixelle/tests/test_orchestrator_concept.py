from pathlib import Path

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.concept import build_concept_artifact


ROOT = Path(__file__).resolve().parents[2]


def _capsule_with_listing(*, listing_text: str, display_name: str = "Demo Serum") -> ContextCapsule:
    return ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={
            "id": "demo_serum",
            "display_name": display_name,
            "category": "cosmetics",
            "market": "VN",
            "brand": "Demo",
            "category_profile_id": "cosmetics_vn",
            "category_profile": {
                "id": "cosmetics_vn",
                "compliance_domain": "cosmetics_vn",
                "concept_requirements": ["listing_grounding"],
            },
            "listing_text": listing_text,
            "listing_visual_identity": {
                "palette": ["white", "green"],
                "tone": "clean shelf-care",
            },
            "asset_gap": {"missing_required_asset_ids": []},
        },
        quality_bar={
            "video_read": f"{display_name} cho cosmetics VN.",
            "shot_variance": 5,
            "motion_energy": 4,
            "visual_density": 4,
        },
    )


def test_concept_artifact_is_grounded_before_beats():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)

    assert concept["product_id"] == "snail_serum"
    assert concept["category_profile_id"] == "cosmetics_vn"
    assert concept["listing_read"]
    assert concept["core_tension"]
    assert concept["visual_world"]
    assert concept["proof_source"]
    assert concept["angle_name"]
    assert concept["angle_rationale"]
    assert concept["anti_template_checks"]["no_prior_project_as_standard"] is True


def test_concept_artifact_is_product_grounded_not_category_template():
    serum_capsule = build_product_context_capsule(ROOT, "snail_serum")
    toy_capsule = ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={
            "id": "baby_texture_book",
            "display_name": "Sách vải kích thích thị giác zig zag",
            "category": "baby_toys",
            "market": "VN",
            "brand": "Demo Baby",
            "category_profile_id": "baby_toys",
            "category_profile": {
                "id": "baby_toys",
                "compliance_domain": "baby_toys",
                "concept_requirements": [
                    "age_range",
                    "safety_evidence",
                    "parent_benefit",
                ],
            },
            "listing_text": (
                "Sách vải kích thích thị giác zig zag cho trẻ sơ sinh, nhiều "
                "mảng tương phản đen trắng."
            ),
            "listing_visual_identity": {
                "palette": ["black", "white", "primary accents"],
                "tone": "playful visual stimulation",
            },
            "asset_gap": {"missing_required_asset_ids": []},
        },
        quality_bar={
            "video_read": (
                "Sách vải kích thích thị giác zig zag cho baby_toys VN, "
                "tông black/white/primary accents."
            ),
            "shot_variance": 6,
            "motion_energy": 5,
            "visual_density": 4,
        },
    )

    serum_concept = build_concept_artifact(serum_capsule)
    toy_concept = build_concept_artifact(toy_capsule)

    assert "Serum Ốc Sên Beauty Visage" in serum_concept["listing_read"]
    assert "zig zag" in toy_concept["listing_read"]
    assert "Serum Ốc Sên Beauty Visage" in serum_concept["angle_rationale"]
    assert "zig zag" in toy_concept["angle_rationale"]
    assert (serum_concept["angle_name"], serum_concept["angle_rationale"]) != (
        toy_concept["angle_name"],
        toy_concept["angle_rationale"],
    )


def test_concept_gate_rejects_listing_that_only_repeats_product_name():
    concept = build_concept_artifact(
        _capsule_with_listing(
            display_name="Demo Serum",
            listing_text="Demo Serum",
        )
    )

    assert concept["taste_gate"]["status"] == "failed"
    assert concept["anti_template_checks"]["product_grounded"] is False
    assert any(
        "product-specific listing detail" in finding
        for finding in concept["taste_gate"]["findings"]
    )


def test_concept_gate_rejects_listing_with_only_context_metadata():
    concept = build_concept_artifact(
        ContextCapsule(
            task_intent="product_video_from_listing",
            product_context={
                "id": "metadata_serum",
                "display_name": "Metadata Serum",
                "category": "cosmetics",
                "market": "VN",
                "brand": "Metadata Brand",
                "origin": "EU",
                "category_profile_id": "cosmetics_vn",
                "category_profile": {
                    "id": "cosmetics_vn",
                    "compliance_domain": "cosmetics_vn",
                    "concept_requirements": ["listing_grounding"],
                },
                "listing_text": (
                    "Metadata Serum. Brand: Metadata Brand. Category: cosmetics. "
                    "Market: VN. Origin: EU. Visual tone: clean shelf-care. "
                    "Palette: white green. Typography: minimal sans."
                ),
                "listing_visual_identity": {
                    "palette": ["white", "green"],
                    "tone": "clean shelf-care",
                    "typography_notes": "minimal sans",
                },
                "asset_gap": {"missing_required_asset_ids": []},
            },
            quality_bar={
                "video_read": (
                    "Metadata Serum cho cosmetics VN, tong white/green, "
                    "nghieng clean shelf-care."
                ),
                "shot_variance": 5,
                "motion_energy": 4,
                "visual_density": 4,
            },
        )
    )

    assert concept["taste_gate"]["status"] == "failed"
    assert concept["anti_template_checks"]["product_grounded"] is False
    assert concept["grounding_evidence"] == ""


def test_concept_gate_rejects_listing_with_only_schema_context_metadata():
    concept = build_concept_artifact(
        ContextCapsule(
            task_intent="product_video_from_listing",
            product_context={
                "id": "schema_only_serum",
                "display_name": "Schema Only Serum",
                "category": "cosmetics",
                "market": "VN",
                "brand": "Schema Brand",
                "origin": "EU",
                "category_profile_id": "cosmetics_vn",
                "category_profile": {
                    "id": "cosmetics_vn",
                    "display_name": "Cosmetics VN",
                    "compliance_domain": "cosmetics_vn",
                    "concept_requirements": [
                        "listing_grounding",
                        "soft_claims",
                        "visual_identity",
                    ],
                },
                "listing_text": (
                    "category_profile_id cosmetics_vn. compliance_domain cosmetics_vn. "
                    "concept_requirements listing_grounding soft_claims visual_identity. "
                    "asset_gap missing_required_asset_ids. quality_bar shot_variance "
                    "motion_energy visual_density. labels category profile compliance "
                    "requirements missing required asset quality bar variance energy density."
                ),
                "listing_visual_identity": {
                    "labels": ["visual_identity", "palette", "tone"],
                    "palette": ["white", "green"],
                    "tone": "clean shelf-care",
                },
                "asset_gap": {
                    "labels": ["asset_gap", "missing_required_asset_ids"],
                    "missing_required_asset_ids": ["hero_packshot"],
                },
            },
            quality_bar={
                "labels": ["quality_bar", "shot_variance", "motion_energy", "visual_density"],
                "video_read": "cosmetics_vn quality_bar shot_variance motion_energy visual_density",
                "shot_variance": 5,
                "motion_energy": 4,
                "visual_density": 4,
            },
        )
    )

    assert concept["taste_gate"]["status"] == "failed"
    assert concept["anti_template_checks"]["product_grounded"] is False
    assert concept["grounding_evidence"] == ""


def test_concept_gate_accepts_distinct_product_specific_listing_detail():
    concept = build_concept_artifact(
        _capsule_with_listing(
            display_name="Demo Serum",
            listing_text=(
                "Demo Serum texture gel trong, finish ráo nhẹ, dùng dưới lớp makeup "
                "không vón."
            ),
        )
    )

    assert concept["taste_gate"]["status"] == "pending"
    assert concept["anti_template_checks"]["product_grounded"] is True
    assert "texture" in concept["grounding_evidence"]
    assert "finish" in concept["listing_read"]
    assert "texture" in concept["angle_rationale"]


def test_concept_artifact_marks_angle_fields_as_provisional_gate_input():
    concept = build_concept_artifact(
        _capsule_with_listing(
            display_name="Demo Serum",
            listing_text="Demo Serum texture gel trong, finish ráo nhẹ.",
        )
    )

    assert concept["artifact_role"] == "phase_d_gate_input"
    assert concept["authoring_status"] == "provisional_not_final_copy"
    assert "provisional" in concept["angle_name"].lower()
    assert "gate input" in concept["angle_rationale"]
