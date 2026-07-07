from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


def find_repo_root() -> Path:
    """Repo root resolved from this module's location (…/pixelle/pixelle_video/indexing/ → 3 parents up),
    NOT from Path.cwd() — the validator must work no matter which directory it is invoked from (F1)."""
    return Path(__file__).resolve().parents[3]


ONBOARDING_DOCS = (
    "START_HERE.md",
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
)

INDEXES = (
    "docs/superpowers/INDEX.md",
    "docs/memory-glossary.md",
    "openmontage/skills/INDEX.md",
    "openmontage/PROJECT_CONTEXT.md",
    "openmontage/AGENT_GUIDE.md",
)

RUNTIME_MODULES = (
    "pixelle/pixelle_video/agents/contracts.py",
    "pixelle/pixelle_video/agents/router.py",
    "pixelle/pixelle_video/pipelines/adaptive_video_export.py",
    "pixelle/pixelle_video/orchestrator/run_product_video.py",
    "pixelle/pixelle_video/orchestrator/approve_paid_asset.py",
    "pixelle/pixelle_video/orchestrator/generate_paid_asset.py",
    "pixelle/pixelle_video/agents/editor.py",
    "pixelle/pixelle_video/pipelines/native_koc.py",
    "pixelle/pixelle_video/services/qa.py",
    "pixelle/pixelle_video/services/compliance.py",
    "pixelle/pixelle_video/services/taste_critic.py",
)

COMMAND_PATHS = (
    "verify.ps1",
    "pixelle/run_editor.py",
    "pixelle/run_aloe_brain.py",
)

COMMAND_MODULES = (
    "pixelle_video.orchestrator.run_product_video",
    "pixelle_video.orchestrator.approve_paid_asset",
    "pixelle_video.orchestrator.generate_paid_asset",
)


def _existing(root: Path, paths: tuple[str, ...]) -> list[str]:
    return [path for path in paths if (root / path).exists()]


def generate_project_index(root: Path) -> dict[str, Any]:
    root = Path(root)
    return {
        "schema_version": 1,
        "canonical_branch": "phase1-test-net",
        "onboarding_docs": _existing(root, ONBOARDING_DOCS),
        "indexes": _existing(root, INDEXES),
        "runtime_modules": _existing(root, RUNTIME_MODULES),
        "commands": _existing(root, COMMAND_PATHS),
        "module_commands": list(COMMAND_MODULES),
        "product_registry": "pixelle/data/products.index.json",
        "category_profiles": "pixelle/data/category_profiles.json",
        "bgm_registry": "pixelle/data/bgm.index.json",
        "asset_manifest": "pixelle/data/assets.manifest.json",
        "run_root": "pixelle/runs",
        "e2e_spec": "docs/superpowers/specs/2026-07-04-e2e-orchestrator-foundation-design.md",
    }


def validate_project_index(root: Path, index: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    missing: list[str] = []
    for field in ("onboarding_docs", "indexes", "runtime_modules", "commands"):
        for value in index.get(field, ()):
            value = str(value)
            if not (root / value).exists():
                missing.append(str(value))
    for field in ("product_registry", "category_profiles", "bgm_registry", "asset_manifest", "e2e_spec"):
        value = index.get(field)
        if value and not (root / str(value)).exists():
            missing.append(str(value))
    return missing


def load_project_index(root: Path) -> dict[str, Any]:
    return json.loads((Path(root) / "PROJECT_INDEX.json").read_text(encoding="utf-8"))


def write_project_index(root: Path) -> Path:
    root = Path(root)
    path = root / "PROJECT_INDEX.json"
    path.write_text(
        json.dumps(generate_project_index(root), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    write_project_index(find_repo_root())
