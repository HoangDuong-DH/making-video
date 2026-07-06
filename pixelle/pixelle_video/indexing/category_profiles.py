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
    "voice_persona",
    "asset_generation_policy",
    "concept_requirements",
)


def validate_category_profile(profile_id: str, profile: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if profile.get("id") != profile_id:
        errors.append(f"category profile {profile_id}.id mismatch")
    for field in REQUIRED_PROFILE_FIELDS:
        if field not in profile:
            errors.append(f"category profile {profile_id} missing {field}")

    for field in ("id", "market", "compliance_domain", "claim_posture"):
        if not isinstance(profile.get(field), str) or not profile.get(field, "").strip():
            errors.append(
                f"category profile {profile_id} {field} must be a non-empty string"
            )

    for field in ("required_human_gates", "bgm_registry", "concept_requirements"):
        value = profile.get(field)
        if not isinstance(value, list) or not value:
            errors.append(f"category profile {profile_id} {field} must be a non-empty list")
        elif not all(isinstance(item, str) and item.strip() for item in value):
            errors.append(
                f"category profile {profile_id} {field} must contain non-empty strings"
            )

    persona = profile.get("voice_persona")
    if not isinstance(persona, Mapping):
        errors.append(f"category profile {profile_id} voice_persona must be an object")
    else:
        default = persona.get("default")
        if not isinstance(default, Mapping):
            errors.append(
                f"category profile {profile_id} voice_persona.default must be an object"
            )
            errors.append(
                f"category profile {profile_id} voice_persona.default.voice_name must be a non-empty string"
            )
        elif not isinstance(default.get("voice_name"), str) or not default.get(
            "voice_name", ""
        ).strip():
            errors.append(
                f"category profile {profile_id} voice_persona.default.voice_name must be a non-empty string"
            )

    policy = profile.get("asset_generation_policy")
    if not isinstance(policy, Mapping):
        errors.append(
            f"category profile {profile_id}.asset_generation_policy must be an object"
        )
    elif policy.get("paid_i2v_allowed") and policy.get("requires_approval") is not True:
        errors.append(
            f"category profile {profile_id} paid_i2v requires approval gate"
        )
    return errors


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
        errors.extend(validate_category_profile(profile_id, profile))
    return errors
