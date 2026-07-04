from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


CATEGORY_PROFILES_PATH = Path("pixelle/data/category_profiles.json")

REQUIRED_PROFILE_FIELDS = (
    "id",
    "market",
    "compliance_domain",
    "claim_posture",
    "required_human_gates",
    "bgm_registry",
    "asset_generation_policy",
    "concept_requirements",
)


def load_category_profiles(root: Path) -> dict[str, dict[str, Any]]:
    data = json.loads((Path(root) / CATEGORY_PROFILES_PATH).read_text(encoding="utf-8"))
    return dict(data.get("profiles", {}))


def get_category_profile(root: Path, profile_id: str) -> dict[str, Any]:
    profiles = load_category_profiles(root)
    if profile_id not in profiles:
        raise KeyError(profile_id)
    return dict(profiles[profile_id])


def validate_category_profiles(
    root: Path, registry: Mapping[str, Any]
) -> list[str]:
    _ = Path(root)
    errors: list[str] = []
    for profile_id, profile in registry.items():
        if not isinstance(profile, Mapping):
            errors.append(f"category profile {profile_id} must be an object")
            continue
        if profile.get("id") != profile_id:
            errors.append(f"category profile {profile_id}.id mismatch")
        for field in REQUIRED_PROFILE_FIELDS:
            if field not in profile:
                errors.append(f"category profile {profile_id} missing {field}")
        policy = profile.get("asset_generation_policy")
        if not isinstance(policy, Mapping):
            errors.append(
                f"category profile {profile_id}.asset_generation_policy must be an object"
            )
            continue
        if policy.get("paid_i2v_allowed") and policy.get("requires_approval") is not True:
            errors.append(
                f"category profile {profile_id} paid_i2v requires approval gate"
            )
    return errors
