from datetime import datetime, timezone
from pathlib import Path

from pixelle_video.orchestrator.run_state import ensure_run_dir, make_run_id, run_dir_for


def test_make_run_id_is_stable_ascii_timestamp():
    now = datetime(2026, 7, 4, 8, 9, 10, tzinfo=timezone.utc)

    assert make_run_id(now) == "20260704T080910Z"


def test_run_dir_uses_product_id_and_run_id_under_pixelle_runs(tmp_path: Path):
    path = run_dir_for(tmp_path, "snail_serum", "20260704T080910Z")

    assert path == tmp_path / "pixelle" / "runs" / "snail_serum" / "20260704T080910Z"


def test_ensure_run_dir_creates_directory(tmp_path: Path):
    path = ensure_run_dir(tmp_path, "snail_serum", "run_a")

    assert path.is_dir()
