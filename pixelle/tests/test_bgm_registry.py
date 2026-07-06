from pathlib import Path

from pixelle_video.indexing.bgm import load_bgm_registry, resolve_bgm_file, validate_bgm_registry
from pixelle_video.indexing.category_profiles import load_category_profiles


ROOT = Path(__file__).resolve().parents[2]


def test_bgm_registry_resolves_profile_id_to_engine_file():
    registry = load_bgm_registry(ROOT)

    assert resolve_bgm_file(ROOT, "skincare_soft_trust") == "bgm.mp3"
    assert registry["skincare_soft_trust"]["file"] == "bgm.mp3"


def test_bgm_registry_covers_category_profile_bgm_ids():
    errors = validate_bgm_registry(ROOT, load_bgm_registry(ROOT), load_category_profiles(ROOT))

    assert errors == []


def test_bgm_registry_reports_unknown_profile_reference():
    profiles = load_category_profiles(ROOT)
    broken = dict(profiles)
    profile = dict(broken["cosmetics_vn"])
    profile["bgm_registry"] = [*profile["bgm_registry"], "missing_music_id"]
    broken["cosmetics_vn"] = profile

    errors = validate_bgm_registry(ROOT, load_bgm_registry(ROOT), broken)

    assert "category profile cosmetics_vn references unknown bgm_id missing_music_id" in errors
