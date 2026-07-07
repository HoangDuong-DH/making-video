"""approve_paid_asset - append-only human approval ledger for paid asset generation.

This records approval evidence only. It never calls a paid provider and never
marks an asset as present. Rendering remains blocked until generation produces
an actual asset path.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from pixelle_video.indexing.assets import asset_gap_report
from pixelle_video.indexing.products import get_product
from pixelle_video.indexing.project_index import find_repo_root


LEDGER_RELATIVE_PATH = Path("pixelle") / "data" / "paid_asset_approvals.jsonl"


def default_ledger_path(root: Path | None = None) -> Path:
    root = Path(root) if root else find_repo_root()
    return root / LEDGER_RELATIVE_PATH


def load_approvals(ledger_path: Path | None = None) -> list[dict[str, Any]]:
    path = Path(ledger_path) if ledger_path else default_ledger_path()
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except Exception:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def record_approval(
    product_id: str,
    asset_id: str,
    *,
    generation_option: Mapping[str, Any],
    approved_budget_usd: float,
    note: str = "",
    ledger_path: Path | None = None,
) -> dict[str, Any]:
    record = {
        "product_id": product_id,
        "asset_id": asset_id,
        "approved": True,
        "approved_budget_usd": float(approved_budget_usd),
        "provider": generation_option.get("provider"),
        "tier": generation_option.get("tier"),
        "estimated_cost_usd": float(generation_option.get("estimated_cost_usd", 0.0) or 0.0),
        "cache_key": generation_option.get("cache_key"),
        "note": note,
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    path = Path(ledger_path) if ledger_path else default_ledger_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def latest_matching_approval(
    product_id: str,
    asset_id: str,
    *,
    generation_option: Mapping[str, Any],
    ledger_path: Path | None = None,
) -> dict[str, Any] | None:
    estimated = float(generation_option.get("estimated_cost_usd", 0.0) or 0.0)
    cache_key = generation_option.get("cache_key")
    provider = generation_option.get("provider")
    tier = generation_option.get("tier")
    for record in reversed(load_approvals(ledger_path)):
        if record.get("product_id") != product_id or record.get("asset_id") != asset_id:
            continue
        if record.get("approved") is not True:
            continue
        if float(record.get("approved_budget_usd", 0.0) or 0.0) + 1e-9 < estimated:
            continue
        if provider and record.get("provider") != provider:
            continue
        if tier and record.get("tier") != tier:
            continue
        if cache_key and record.get("cache_key") != cache_key:
            continue
        return dict(record)
    return None


def _paid_generation_option(root: Path, product_id: str, asset_id: str) -> dict[str, Any]:
    get_product(root, product_id)
    gap = asset_gap_report(root, product_id)
    if asset_id not in gap.get("paid_generatable_asset_ids", []):
        raise ValueError(f"{asset_id} is not a paid generatable asset for {product_id}")
    option = gap.get("generation_options", {}).get(asset_id)
    if not isinstance(option, Mapping):
        raise ValueError(f"{asset_id} has no generation option")
    return dict(option)


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description="Record human approval for a paid generated asset. Does not call the provider."
    )
    parser.add_argument("product_id")
    parser.add_argument("asset_id")
    parser.add_argument("--budget", type=float, required=True)
    parser.add_argument("--note", default="")
    parser.add_argument("--ledger")
    args = parser.parse_args(argv)

    root = find_repo_root()
    try:
        option = _paid_generation_option(root, args.product_id, args.asset_id)
    except (KeyError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    estimated = float(option.get("estimated_cost_usd", 0.0) or 0.0)
    if args.budget + 1e-9 < estimated:
        print(
            f"approved budget ${args.budget:.2f} is below estimated cost ${estimated:.2f}",
            file=sys.stderr,
        )
        return 1

    ledger = Path(args.ledger) if args.ledger else default_ledger_path(root)
    record = record_approval(
        args.product_id,
        args.asset_id,
        generation_option=option,
        approved_budget_usd=args.budget,
        note=args.note,
        ledger_path=ledger,
    )
    print(json.dumps({**record, "ledger": str(ledger)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
