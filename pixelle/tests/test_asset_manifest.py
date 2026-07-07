from pathlib import Path

from pixelle_video.indexing.assets import (
    asset_gap_report,
    load_asset_manifest,
    validate_asset_manifest,
)


ROOT = Path(__file__).resolve().parents[2]


def test_asset_manifest_validates_existing_paths():
    manifest = load_asset_manifest(ROOT)

    assert validate_asset_manifest(ROOT, manifest) == []


def test_snail_serum_asset_gap_report_splits_present_and_missing():
    report = asset_gap_report(ROOT, "snail_serum")

    assert report["product_id"] == "snail_serum"
    assert "snail_product_cutout" in report["present_asset_ids"]
    assert "snail_native_koc_footage" not in report["missing_required_asset_ids"]
    assert "snail_native_koc_footage" in report["paid_generatable_asset_ids"]
    assert "snail_final_vo" in report["generatable_asset_ids"]


def test_asset_gap_report_marks_vieneu_vo_as_generatable_not_human_blocked():
    report = asset_gap_report(ROOT, "snail_serum")

    assert "snail_final_vo" not in report["human_gate_asset_ids"]
    assert report["generation_options"]["snail_final_vo"]["provider"] == "vieneu"


def test_paid_i2v_footage_reports_cost_cache_and_approval_gate():
    report = asset_gap_report(ROOT, "snail_serum")
    option = report["generation_options"]["snail_native_koc_footage"]

    assert "snail_native_koc_footage" in report["human_gate_asset_ids"]
    assert option["provider"] == "runninghub_i2v"
    assert option["tier"] == "seedance"
    assert option["estimated_cost_usd"] > 0
    assert option["approved_required"] is True
    assert option["cache_key"]
