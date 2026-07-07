import subprocess
from pathlib import Path

from pixelle_video.indexing.validate import validate_all


ROOT = Path(__file__).resolve().parents[2]


def test_validate_all_returns_no_errors():
    errors = [error for error in validate_all(ROOT) if not error.startswith("warn:")]
    assert not [error for error in errors if "category profile" in error.lower()]
    assert errors == []


def test_validate_module_cli_exits_zero():
    result = subprocess.run(
        [str(ROOT / "pixelle/.venv/Scripts/python.exe"), "-m", "pixelle_video.indexing.validate"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "INDEX VALIDATION: OK" in result.stdout


def test_validate_module_cli_works_from_pixelle_cwd():
    # F1: root must be found from the module location, not Path.cwd() — running from pixelle/ used to crash
    result = subprocess.run(
        [str(ROOT / "pixelle/.venv/Scripts/python.exe"), "-m", "pixelle_video.indexing.validate"],
        cwd=ROOT / "pixelle",
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr[-400:]
    assert "INDEX VALIDATION: OK" in result.stdout


def test_machine_local_media_missing_is_warning_not_error():
    # F2: gitignored local media (footage/renders) must not fail a fresh clone — warn instead
    from pixelle_video.indexing.assets import validate_asset_manifest
    manifest = {"assets": {
        "x_local": {"product_id": "p", "kind": "listing_image", "path": "no/such/file.png",
                    "status": "present", "machine_local": True},
        "x_hard": {"product_id": "p", "kind": "listing_image", "path": "no/such/file2.png",
                   "status": "present"},
    }}
    out = validate_asset_manifest(ROOT, manifest)
    assert any(e.startswith("warn:") and "x_local" in e for e in out)
    assert any((not e.startswith("warn:")) and "x_hard" in e for e in out)


def test_latest_outputs_missing_is_warning_not_error():
    from pixelle_video.indexing.products import validate_products
    products = {"p": {"id": "p", "display_name": "P", "category_profile_id": "cosmetics_vn",
                      "listing_visual_identity": {"palette": ["x"]},
                      "vo_scripts": [], "latest_outputs": ["no/such/out.mp4"]}}
    out = validate_products(ROOT, products)
    assert any(e.startswith("warn:") and "latest_outputs" in e for e in out)
    assert not [e for e in out if not e.startswith("warn:")]


def test_brain_data_missing_is_warning_not_error():
    from pixelle_video.indexing.products import validate_products
    products = {"p": {"id": "p", "display_name": "P", "category_profile_id": "cosmetics_vn",
                      "listing_visual_identity": {"palette": ["x"]},
                      "vo_scripts": [], "brain_data": ["pixelle/data/brain/missing.json"]}}
    out = validate_products(ROOT, products)
    assert any(e.startswith("warn:") and "brain_data missing" in e for e in out)
    assert not [e for e in out if not e.startswith("warn:")]
