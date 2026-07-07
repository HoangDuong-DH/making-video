from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from pixelle_video.indexing.products import get_product
from pixelle_video.services.runninghub_i2v import job_key


ASSETS_PATH = Path("pixelle/data/assets.manifest.json")


def load_asset_manifest(root: Path) -> dict[str, Any]:
    return json.loads((Path(root) / ASSETS_PATH).read_text(encoding="utf-8"))


def validate_asset_manifest(root: Path, manifest: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    errors: list[str] = []
    for asset_id, asset in manifest.get("assets", {}).items():
        status = asset.get("status")
        path = asset.get("path", "")
        if status == "present" and (not path or not (root / path).exists()):
            # machine-local media (footage/renders are gitignored by design) must not fail a fresh clone (F2)
            if asset.get("machine_local"):
                errors.append(f"warn: {asset_id}.path missing on this machine (machine_local)")
            else:
                errors.append(f"{asset_id}.path missing")
        if status in {"generatable", "generatable_paid"} and not asset.get("generation"):
            errors.append(f"{asset_id}.generation missing")
        if status == "generatable_paid":
            generation = asset.get("generation") or {}
            if generation.get("approved_required") is not True:
                errors.append(f"{asset_id}.generation approved_required must be true")
            if not generation.get("provider"):
                errors.append(f"{asset_id}.generation provider missing")
            if float(generation.get("estimated_cost_usd", -1)) < 0:
                errors.append(f"{asset_id}.generation estimated_cost_usd invalid")
        if status not in {"present", "missing", "generatable", "generatable_paid"}:
            errors.append(f"{asset_id}.status invalid")
    return errors


def _generation_option(asset: Mapping[str, Any]) -> dict[str, Any]:
    option = dict(asset.get("generation", {}) or {})
    if asset.get("status") == "generatable_paid":
        params = option.get("params") if isinstance(option.get("params"), Mapping) else {}
        option.setdefault("paid", True)
        option.setdefault("approved_required", True)
        option.setdefault(
            "cache_key",
            job_key(
                str(option.get("source_image", "")),
                str(option.get("prompt", "")),
                tier=str(option.get("tier", "draft")),
                **dict(params),
            ),
        )
    return option


def asset_gap_report(root: Path, product_id: str) -> dict[str, Any]:
    get_product(root, product_id)
    manifest = load_asset_manifest(root)
    present: list[str] = []
    missing_required: list[str] = []
    generatable: list[str] = []
    paid_generatable: list[str] = []
    human_gate: list[str] = []
    generation_options: dict[str, Any] = {}

    for asset_id, asset in manifest.get("assets", {}).items():
        if asset.get("product_id") != product_id:
            continue
        status = asset.get("status")
        if status == "present":
            present.append(asset_id)
        elif status == "generatable":
            generatable.append(asset_id)
            generation_options[asset_id] = _generation_option(asset)
        elif status == "generatable_paid":
            paid_generatable.append(asset_id)
            generation_options[asset_id] = _generation_option(asset)
            if asset.get("human_gate") or generation_options[asset_id].get("approved_required"):
                human_gate.append(asset_id)
        elif status == "missing":
            missing_required.append(asset_id)
            if asset.get("human_gate"):
                human_gate.append(asset_id)

    return {
        "product_id": product_id,
        "present_asset_ids": present,
        "missing_required_asset_ids": missing_required,
        "generatable_asset_ids": generatable,
        "paid_generatable_asset_ids": paid_generatable,
        "human_gate_asset_ids": human_gate,
        "generation_options": generation_options,
    }
