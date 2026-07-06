"""verify_listing — human-input CLI #2 (amendment "Human Input CLI Is Part Of The Loop").

    python -m pixelle_video.orchestrator.verify_listing <product_id> [--note "..."] [--ledger <path>]

Records that a HUMAN verified the product listing facts/claims. Evidence lives in an
APPEND-ONLY JSONL ledger (pixelle/data/listing_verifications.jsonl) — products.index.json
and historical run reports are never mutated. The orchestrator context reads this ledger
to clear the LISTING_VERIFICATION_REQUIRED human gate for future runs.

Ledger record shape: {"product_id": ..., "verified": true, "note": ..., "ts": isoformat}.
Loading is tolerant of corrupt lines, mirroring adas eval_store.load_eval_set.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from pixelle_video.indexing.products import get_product
from pixelle_video.indexing.project_index import find_repo_root

LEDGER_RELATIVE_PATH = Path("pixelle") / "data" / "listing_verifications.jsonl"


def default_ledger_path(root: Path | None = None) -> Path:
    # resolved from the repo root (via __file__), never Path.cwd() (F1)
    root = Path(root) if root else find_repo_root()
    return root / LEDGER_RELATIVE_PATH


def load_verifications(ledger_path: Path | None = None) -> list[dict]:
    """All verification records; tolerant of corrupt lines like eval_store.load_eval_set."""
    path = Path(ledger_path) if ledger_path else default_ledger_path()
    if not path.exists():
        return []
    records: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except Exception:
            continue  # skip a corrupt line rather than crash the whole load
        if isinstance(record, dict):
            records.append(record)
    return records


def is_listing_verified(product_id: str, *, ledger_path: Path | None = None) -> bool:
    return any(
        record.get("product_id") == product_id and record.get("verified") is True
        for record in load_verifications(ledger_path)
    )


def record_verification(
    product_id: str, *, note: str = "", ledger_path: Path | None = None
) -> dict:
    """APPEND one verification record. Never rewrites existing lines."""
    record = {
        "product_id": product_id,
        "verified": True,
        "note": note,
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    path = Path(ledger_path) if ledger_path else default_ledger_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def main(argv: Sequence[str] | None = None) -> int:
    # CLI prints Vietnamese text — force utf-8 before anything else (B1)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description="Ghi nhận người dùng đã kiểm chứng listing của một sản phẩm (ledger append-only)."
    )
    parser.add_argument("product_id", help="id sản phẩm trong products.index.json")
    parser.add_argument("--note", default="", help="ghi chú kiểm chứng")
    parser.add_argument(
        "--ledger",
        help="đường dẫn ledger (mặc định pixelle/data/listing_verifications.jsonl)",
    )
    args = parser.parse_args(argv)

    root = find_repo_root()
    try:
        get_product(root, args.product_id)
    except KeyError:
        print(
            f"Không tìm thấy sản phẩm '{args.product_id}' trong products.index.json — "
            "kiểm tra lại product_id trước khi xác nhận listing.",
            file=sys.stderr,
        )
        return 1

    ledger = Path(args.ledger) if args.ledger else default_ledger_path(root)
    record = record_verification(args.product_id, note=args.note, ledger_path=ledger)
    print(
        json.dumps(
            {**record, "ledger": str(ledger)},
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
