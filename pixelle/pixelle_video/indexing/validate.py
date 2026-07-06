from __future__ import annotations

import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Sequence

from pixelle_video.indexing.assets import load_asset_manifest, validate_asset_manifest
from pixelle_video.indexing.bgm import load_bgm_registry, validate_bgm_registry
from pixelle_video.indexing.category_profiles import (
    load_category_profiles,
    validate_category_profiles,
)
from pixelle_video.indexing.products import load_products, validate_products
from pixelle_video.indexing.project_index import (
    generate_project_index,
    load_project_index,
    validate_project_index,
)
from pixelle_video.orchestrator.run_product_video import run_product_video


def validate_orchestrator_dry_run(root: Path) -> list[str]:
    errors: list[str] = []
    with TemporaryDirectory(prefix="koc_orchestrator_validate_") as tmp:
        tmp_path = Path(tmp)
        report = run_product_video(
            "snail_serum",
            tmp_path / "snail.mp4",
            root=root,
            run_id="verify_dry_run",
            eval_store_path=tmp_path / "eval_store.jsonl",
        )
        if report.get("product_id") != "snail_serum":
            errors.append("orchestrator dry-run product_id mismatch")
        if report.get("status") not in {"blocked", "ready_to_render"}:
            errors.append("orchestrator dry-run invalid status")
        if not report.get("human_gates"):
            errors.append("orchestrator dry-run missing human_gates")
        if not (Path(report["paths"]["run_dir"]) / "report.json").exists():
            errors.append("orchestrator dry-run missing report.json")
        run_dir = Path(report["paths"]["run_dir"])
        run_root = Path(root) / "pixelle" / "runs"
        if run_dir.exists() and run_root in run_dir.parents:
            shutil.rmtree(run_dir)
    return errors


def validate_all(root: Path) -> list[str]:
    root = Path(root)
    errors: list[str] = []

    generated = generate_project_index(root)
    committed = load_project_index(root)
    if committed != generated:
        errors.append("PROJECT_INDEX.json stale")
        errors.append(
            json.dumps(
                {"expected": generated, "actual": committed},
                ensure_ascii=False,
                sort_keys=True,
            )
        )

    category_profiles = load_category_profiles(root)
    errors.extend(validate_project_index(root, committed))
    errors.extend(validate_category_profiles(root, category_profiles))
    errors.extend(validate_bgm_registry(root, load_bgm_registry(root), category_profiles))
    errors.extend(validate_products(root, load_products(root)))
    errors.extend(validate_asset_manifest(root, load_asset_manifest(root)))
    errors.extend(validate_orchestrator_dry_run(root))
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    from pixelle_video.indexing.project_index import find_repo_root

    try:
        root = find_repo_root()
        results = validate_all(root)
    except Exception as exc:  # a broken index must FAIL cleanly, never a raw traceback (F1)
        print("INDEX VALIDATION: FAIL")
        print(f"- exception: {exc}")
        return 1
    warnings = [r for r in results if r.startswith("warn:")]
    errors = [r for r in results if not r.startswith("warn:")]
    for warning in warnings:
        print(f"- {warning}")
    if errors:
        print("INDEX VALIDATION: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("INDEX VALIDATION: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
