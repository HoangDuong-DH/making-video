from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from pixelle_video.indexing.assets import load_asset_manifest, validate_asset_manifest
from pixelle_video.indexing.products import load_products, validate_products
from pixelle_video.indexing.project_index import (
    generate_project_index,
    load_project_index,
    validate_project_index,
)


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

    errors.extend(validate_project_index(root, committed))
    errors.extend(validate_products(root, load_products(root)))
    errors.extend(validate_asset_manifest(root, load_asset_manifest(root)))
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
