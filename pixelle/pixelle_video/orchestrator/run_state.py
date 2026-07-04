from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def make_run_id(now: datetime | None = None) -> str:
    value = now or datetime.now(timezone.utc)
    value = value.astimezone(timezone.utc)
    return value.strftime("%Y%m%dT%H%M%SZ")


def run_dir_for(root: Path, product_id: str, run_id: str) -> Path:
    return Path(root) / "pixelle" / "runs" / product_id / run_id


def ensure_run_dir(root: Path, product_id: str, run_id: str) -> Path:
    path = run_dir_for(root, product_id, run_id)
    path.mkdir(parents=True, exist_ok=True)
    return path
