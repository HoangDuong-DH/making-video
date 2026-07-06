from pathlib import Path

import pytest

from pixelle_video.indexing.category_profiles import (
    get_category_profile,
    load_category_profiles,
    validate_category_profiles,
)
from pixelle_video.indexing.products import get_product


ROOT = Path(__file__).resolve().parents[2]


def test_snail_serum_declares_cosmetics_profile():
    product = get_product(ROOT, "snail_serum")
    assert product["category_profile_id"] == "cosmetics_vn"
    profile = get_category_profile(ROOT, product["category_profile_id"])
    assert profile["compliance_domain"] == "cosmetics_vn"
    assert "bgm_registry" in profile
    assert profile["voice_persona"]["default"]["voice_name"]


def test_baby_toys_profile_exists_and_is_not_cosmetics():
    profile = get_category_profile(ROOT, "baby_toys")
    assert profile["compliance_domain"] == "baby_toys"
    assert profile["compliance_domain"] != "cosmetics_vn"


def test_unknown_category_profile_fails_closed():
    with pytest.raises(KeyError):
        get_category_profile(ROOT, "unknown_profile")


def test_category_profiles_validate_required_fields():
    registry = load_category_profiles(ROOT)

    errors = validate_category_profiles(ROOT, registry)

    assert errors == []


def test_category_profiles_reject_malformed_known_profile():
    registry = load_category_profiles(ROOT)
    malformed = dict(registry)
    broken = dict(malformed["cosmetics_vn"])
    broken["compliance_domain"] = ""
    broken["claim_posture"] = ""
    broken["bgm_registry"] = []
    broken["concept_requirements"] = "listing_read"
    broken["voice_persona"] = {}
    malformed["cosmetics_vn"] = broken

    errors = validate_category_profiles(ROOT, malformed)

    assert "category profile cosmetics_vn compliance_domain must be a non-empty string" in errors
    assert "category profile cosmetics_vn claim_posture must be a non-empty string" in errors
    assert "category profile cosmetics_vn bgm_registry must be a non-empty list" in errors
    assert "category profile cosmetics_vn concept_requirements must be a non-empty list" in errors
    assert "category profile cosmetics_vn voice_persona.default.voice_name must be a non-empty string" in errors
