"""Generate approved paid assets through the existing cost-controlled i2v service.

This module is the orchestrator bridge, not a provider client. It enforces the
asset manifest + append-only approval ledger before delegating to an injected
client. Tests use a fake client; real paid calls must be wired explicitly at the
call site and never happen during a dry-run.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from pixelle_video.indexing.assets import ASSETS_PATH, asset_gap_report, load_asset_manifest
from pixelle_video.indexing.project_index import find_repo_root
from pixelle_video.orchestrator import approve_paid_asset
from pixelle_video.services import compliance
from pixelle_video.services.runninghub_i2v import Budget, generate_shot


PaidAssetClient = Callable[..., Mapping[str, Any]]


def _write_json(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _default_run_dir(root: Path, product_id: str, run_id: str) -> Path:
    return Path(root) / "pixelle" / "runs" / product_id / run_id / "paid_assets"


def _default_cache_manifest(root: Path) -> Path:
    return Path(root) / "pixelle" / "runs" / "paid_i2v_cache.jsonl"


def _public_dir(root: Path) -> Path:
    return Path(root) / "openmontage" / "remotion-composer" / "public"


def _resolve_source_image(root: Path, source_image: str) -> Path:
    source = Path(source_image)
    if source.is_absolute():
        return source
    candidates = [
        Path(root) / source,
        _public_dir(root) / source,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[-1]


def _manifest_relative(root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _asset_generation_option(root: Path, product_id: str, asset_id: str) -> dict[str, Any]:
    gap = asset_gap_report(root, product_id)
    if asset_id not in gap.get("paid_generatable_asset_ids", []):
        raise ValueError(f"{asset_id} is not a paid generatable asset for {product_id}")
    option = gap.get("generation_options", {}).get(asset_id)
    if not isinstance(option, Mapping):
        raise ValueError(f"{asset_id} has no paid generation option")
    return dict(option)


def _update_asset_manifest_after_generation(
    root: Path,
    *,
    product_id: str,
    asset_id: str,
    clip_path: Path,
    result: Mapping[str, Any],
) -> None:
    manifest_path = Path(root) / ASSETS_PATH
    manifest = load_asset_manifest(root)
    asset = dict(manifest.get("assets", {}).get(asset_id, {}))
    if asset.get("product_id") != product_id:
        raise ValueError(f"{asset_id} does not belong to {product_id}")
    asset.update(
        {
            "path": _manifest_relative(root, clip_path),
            "status": "present",
            "provenance": "paid_i2v_generated",
            "machine_local": True,
            "generation_result": {
                "provider": asset.get("generation", {}).get("provider"),
                "tier": result.get("tier") or asset.get("generation", {}).get("tier"),
                "cache_key": result.get("key"),
                "cost_usd": result.get("cost", 0.0),
                "cached": result.get("cached", False),
                "ts": datetime.now(timezone.utc).isoformat(),
            },
        }
    )
    manifest.setdefault("assets", {})[asset_id] = asset
    _write_json(manifest_path, manifest)


def _compliance_floor(prompt: str) -> dict[str, Any]:
    result = compliance.lint({"prompt": prompt})
    if result.get("ok"):
        return {"ok": True}
    return {"ok": False, "reason": "; ".join(result.get("errors", ()))}


def _unconfigured_client(**_kwargs: Any) -> dict[str, Any]:
    return {
        "path": None,
        "error": "paid provider client is not configured in this CLI path",
    }


def generate_paid_asset(
    root: Path,
    product_id: str,
    asset_id: str,
    *,
    run_id: str,
    ledger_path: Path | None = None,
    run_dir: Path | None = None,
    cache_manifest_path: Path | None = None,
    execute: bool = False,
    run_client: PaidAssetClient | None = None,
) -> dict[str, Any]:
    root = Path(root)
    option = _asset_generation_option(root, product_id, asset_id)
    ledger = Path(ledger_path) if ledger_path else approve_paid_asset.default_ledger_path(root)
    approval = approve_paid_asset.latest_matching_approval(
        product_id,
        asset_id,
        generation_option=option,
        ledger_path=ledger,
    )
    run_dir = Path(run_dir) if run_dir else _default_run_dir(root, product_id, run_id)
    report_path = run_dir / f"{asset_id}.generation_report.json"
    source_image = str(option.get("source_image", ""))
    source_path = _resolve_source_image(root, source_image)
    base_report: dict[str, Any] = {
        "schema_version": 1,
        "product_id": product_id,
        "asset_id": asset_id,
        "run_id": run_id,
        "provider": option.get("provider"),
        "tier": option.get("tier"),
        "cache_key": option.get("cache_key"),
        "estimated_cost_usd": float(option.get("estimated_cost_usd", 0.0) or 0.0),
        "source_image": source_image,
        "source_path": str(source_path.resolve()),
        "approved": approval is not None,
        "execute": execute,
        "report_path": str(report_path.resolve()),
    }
    if not source_path.exists():
        report = {
            **base_report,
            "status": "blocked",
            "gate": {
                "code": "SOURCE_ASSET_MISSING",
                "status": "pending",
            },
        }
        _write_json(report_path, report)
        return report
    if approval is None:
        report = {
            **base_report,
            "status": "blocked",
            "gate": {
                "code": "PAID_ASSET_APPROVAL_REQUIRED",
                "status": "pending",
            },
        }
        _write_json(report_path, report)
        return report
    if not execute:
        report = {
            **base_report,
            "status": "approved_ready",
            "approval": {
                "approved_budget_usd": approval.get("approved_budget_usd"),
                "ts": approval.get("ts"),
            },
        }
        _write_json(report_path, report)
        return report

    params = dict(option.get("params", {}) if isinstance(option.get("params"), Mapping) else {})
    budget = Budget(float(approval.get("approved_budget_usd", 0.0) or 0.0))
    client = run_client or _unconfigured_client
    result = generate_shot(
        image=source_image,
        prompt=str(option.get("prompt", "")),
        tier=str(option.get("tier", "draft")),
        manifest_path=str(cache_manifest_path or _default_cache_manifest(root)),
        out_dir=str(_public_dir(root)),
        run_client=client,
        approved=True,
        budget=budget,
        compliance=_compliance_floor,
        **params,
    )
    clip_path = Path(str(result.get("path") or ""))
    if result.get("ok") and clip_path.exists():
        _update_asset_manifest_after_generation(
            root,
            product_id=product_id,
            asset_id=asset_id,
            clip_path=clip_path,
            result={**result, "tier": option.get("tier")},
        )
        status = "generated"
        gate = None
    else:
        status = "failed"
        gate = {
            "code": "PAID_ASSET_GENERATION_FAILED",
            "status": "pending",
        }

    report = {
        **base_report,
        "status": status,
        "approval": {
            "approved_budget_usd": approval.get("approved_budget_usd"),
            "ts": approval.get("ts"),
        },
        "result": dict(result),
        "spent_usd": budget.spent(),
    }
    if gate:
        report["gate"] = gate
    _write_json(report_path, report)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description=(
            "Prepare or execute an approved paid asset generation. Dry-run by "
            "default; this CLI path does not configure a real paid provider."
        )
    )
    parser.add_argument("product_id")
    parser.add_argument("asset_id")
    parser.add_argument("--run-id", default=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"))
    parser.add_argument("--ledger")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)

    root = find_repo_root()
    try:
        report = generate_paid_asset(
            root,
            args.product_id,
            args.asset_id,
            run_id=args.run_id,
            ledger_path=Path(args.ledger) if args.ledger else None,
            execute=args.execute,
        )
    except (KeyError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("status") in {"approved_ready", "generated", "blocked"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
