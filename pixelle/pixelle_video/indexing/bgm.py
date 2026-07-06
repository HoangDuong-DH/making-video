from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


BGM_INDEX_PATH = Path("pixelle/data/bgm.index.json")


def _public_dir(root: Path) -> Path:
    return Path(root) / "openmontage" / "remotion-composer" / "public"


def load_bgm_registry(root: Path) -> dict[str, dict[str, Any]]:
    data = json.loads((Path(root) / BGM_INDEX_PATH).read_text(encoding="utf-8"))
    return dict(data.get("bgm", {}))


def resolve_bgm_file(root: Path, bgm_id: str) -> str:
    registry = load_bgm_registry(root)
    entry = registry.get(str(bgm_id))
    if not isinstance(entry, Mapping):
        raise KeyError(str(bgm_id))
    file_name = entry.get("file")
    if not isinstance(file_name, str) or not file_name.strip():
        raise ValueError(f"bgm_id {bgm_id} has no file")
    return file_name.strip()


def validate_bgm_registry(
    root: Path,
    registry: Mapping[str, Any],
    category_profiles: Mapping[str, Any],
) -> list[str]:
    errors: list[str] = []
    public_dir = _public_dir(Path(root))
    for bgm_id, entry in registry.items():
        if not isinstance(entry, Mapping):
            errors.append(f"bgm {bgm_id} must be an object")
            continue
        if entry.get("id") != bgm_id:
            errors.append(f"bgm {bgm_id}.id mismatch")
        file_name = entry.get("file")
        if not isinstance(file_name, str) or not file_name.strip():
            errors.append(f"bgm {bgm_id} file must be a non-empty string")
        elif not (public_dir / file_name).exists():
            prefix = "warn:" if entry.get("machine_local") else "missing"
            errors.append(f"{prefix} bgm {bgm_id} file missing: {file_name}")

    for profile_id, profile in category_profiles.items():
        if not isinstance(profile, Mapping):
            continue
        for bgm_id in profile.get("bgm_registry", []) or []:
            if bgm_id not in registry:
                errors.append(
                    f"category profile {profile_id} references unknown bgm_id {bgm_id}"
                )
    return errors
