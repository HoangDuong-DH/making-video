import json
from pathlib import Path

from pixelle_video.indexing.project_index import (
    generate_project_index,
    load_project_index,
    validate_project_index,
)


ROOT = Path(__file__).resolve().parents[2]


def test_project_index_matches_generated_output():
    generated = generate_project_index(ROOT)
    committed = json.loads((ROOT / "PROJECT_INDEX.json").read_text(encoding="utf-8"))

    assert committed == generated


def test_project_index_has_required_sections():
    index = load_project_index(ROOT)

    assert index["schema_version"] == 1
    assert index["canonical_branch"] == "phase1-test-net"
    assert "START_HERE.md" in index["onboarding_docs"]
    assert "docs/superpowers/INDEX.md" in index["indexes"]
    assert "openmontage/skills/INDEX.md" in index["indexes"]
    assert "pixelle/pixelle_video/agents/contracts.py" in index["runtime_modules"]
    assert "pixelle/pixelle_video/pipelines/adaptive_video_export.py" in index[
        "runtime_modules"
    ]
    assert "verify.ps1" in index["commands"]
    assert "pixelle_video.orchestrator.run_product_video" in index["module_commands"]
    assert "pixelle_video.orchestrator.approve_paid_asset" in index["module_commands"]
    assert "pixelle_video.orchestrator.generate_paid_asset" in index["module_commands"]
    assert index["product_registry"] == "pixelle/data/products.index.json"
    assert index["category_profiles"] == "pixelle/data/category_profiles.json"
    assert index["bgm_registry"] == "pixelle/data/bgm.index.json"
    assert index["asset_manifest"] == "pixelle/data/assets.manifest.json"


def test_project_index_validation_reports_missing_paths():
    index = load_project_index(ROOT)
    broken = dict(index)
    broken["runtime_modules"] = [*index["runtime_modules"], "missing/module.py"]

    assert "missing/module.py" in validate_project_index(ROOT, broken)
