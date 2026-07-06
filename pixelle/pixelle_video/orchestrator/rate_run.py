"""rate_run — human-input CLI #1 (amendment "Human Input CLI Is Part Of The Loop").

    python -m pixelle_video.orchestrator.rate_run <run_id> <score> [--notes "..."] [--eval-store <path>]

Appends ONE follow-up record to the eval store that references the original run via
plan.follow_up_of. The seed record is NEVER mutated (append-only, like eval_store itself).
The seed's brief is copied verbatim into the follow-up so ADAS `to_tasks()` digests it
as a real task carrying the human rating signal.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from adas_domains.video_plan_authoring.eval_store import load_eval_set, record_outcome
from pixelle_video.indexing.project_index import find_repo_root


def default_eval_store_path(root: Path | None = None) -> Path:
    # resolved from the repo root (via __file__), never Path.cwd() (F1)
    root = Path(root) if root else find_repo_root()
    return root / "pixelle" / "runs" / "eval_store.jsonl"


def find_latest_run_record(records: Sequence[dict], run_id: str) -> dict | None:
    """Newest record whose brief.run_id matches (the store is append-only, so last wins)."""
    for record in reversed(list(records)):
        brief = record.get("brief")
        if isinstance(brief, dict) and brief.get("run_id") == run_id:
            return record
    return None


def rate_run(
    run_id: str,
    score: float,
    *,
    notes: str = "",
    eval_store_path: Path | None = None,
) -> dict:
    """Append the follow-up rating record; raises KeyError when run_id has no seed."""
    store = Path(eval_store_path) if eval_store_path else default_eval_store_path()
    seed = find_latest_run_record(load_eval_set(store), run_id)
    if seed is None:
        raise KeyError(run_id)
    return record_outcome(
        store,
        product=seed.get("product", ""),
        # copy the seed brief verbatim so ADAS to_tasks() digests the follow-up
        brief=copy.deepcopy(seed.get("brief", {})),
        plan={"follow_up_of": run_id},
        human_rating=float(score),
        human_notes=notes,
        ts=datetime.now(timezone.utc).isoformat(),
    )


def main(argv: Sequence[str] | None = None) -> int:
    # CLI prints Vietnamese text — force utf-8 before anything else (B1)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

    parser = argparse.ArgumentParser(
        description="Ghi điểm đánh giá của người dùng cho một run vào eval store (append-only)."
    )
    parser.add_argument("run_id", help="run_id của run cần chấm điểm")
    parser.add_argument("score", type=float, help="điểm người dùng chấm (vd 7.5)")
    parser.add_argument("--notes", default="", help="ghi chú đánh giá")
    parser.add_argument("--eval-store", help="đường dẫn eval store (mặc định pixelle/runs/eval_store.jsonl)")
    args = parser.parse_args(argv)

    store = Path(args.eval_store) if args.eval_store else default_eval_store_path()
    try:
        record = rate_run(
            args.run_id, args.score, notes=args.notes, eval_store_path=store
        )
    except KeyError:
        print(
            f"Không tìm thấy run_id '{args.run_id}' trong eval store {store} — "
            "hãy chạy orchestrator trước hoặc kiểm tra lại run_id.",
            file=sys.stderr,
        )
        return 1
    print(
        json.dumps(
            {
                "run_id": args.run_id,
                "product": record["product"],
                "human_rating": record["human_rating"],
                "store": str(store),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
