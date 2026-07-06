"""Human-input CLI #1: rate_run — append a follow-up eval-store record with the human rating.

Amendment (docs/superpowers/specs/2026-07-04-product-authoring-guardrails-amendment.md, "Human Input CLI"):
`rate-run <run_id> <score>` appends a follow-up record referencing the original run_id.
APPEND-ONLY: the seed record is never mutated. The brief is copied verbatim so ADAS
`to_tasks()` can digest the follow-up record as a real task.
"""
import json
import os
import subprocess
from pathlib import Path

from adas_domains.video_plan_authoring.eval_store import (
    load_eval_set,
    record_outcome,
    to_tasks,
)

ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "pixelle" / ".venv" / "Scripts" / "python.exe"


def _seed_record(store: Path, run_id: str = "run_a", display_name: str = "Serum Ốc Sên Beauty Visage") -> dict:
    brief = {
        "product": "snail_serum",
        "run_id": run_id,
        "display_name": display_name,
        "category_profile_id": "cosmetics_vn",
    }
    record_outcome(
        store,
        product="snail_serum",
        brief=brief,
        plan={"run_id": run_id},
        human_rating=None,
        human_notes="pending",
    )
    return brief


def test_rate_run_appends_follow_up_without_mutating_seed(tmp_path: Path):
    from pixelle_video.orchestrator.rate_run import main

    store = tmp_path / "eval_store.jsonl"
    seed_brief = _seed_record(store)

    rc = main(["run_a", "7.5", "--notes", "khá ổn", "--eval-store", str(store)])

    assert rc == 0
    records = load_eval_set(store)
    assert len(records) == 2
    # append-only: the seed record is untouched
    assert records[0]["human_rating"] is None
    assert records[0]["human_notes"] == "pending"
    follow_up = records[1]
    assert follow_up["product"] == "snail_serum"
    assert follow_up["human_rating"] == 7.5
    assert follow_up["human_notes"] == "khá ổn"
    # brief copied verbatim so ADAS to_tasks() digests it
    assert follow_up["brief"] == seed_brief
    assert follow_up["plan"] == {"follow_up_of": "run_a"}
    assert len(to_tasks(records)) == 2


def test_rate_run_uses_newest_record_for_run_id(tmp_path: Path):
    from pixelle_video.orchestrator.rate_run import main

    store = tmp_path / "eval_store.jsonl"
    _seed_record(store, display_name="bản cũ")
    newest_brief = _seed_record(store, display_name="bản mới nhất")

    rc = main(["run_a", "4", "--eval-store", str(store)])

    assert rc == 0
    records = load_eval_set(store)
    assert len(records) == 3
    assert records[-1]["brief"] == newest_brief
    assert records[-1]["human_rating"] == 4.0


def test_rate_run_unknown_run_id_exits_1_cleanly(tmp_path: Path):
    store = tmp_path / "eval_store.jsonl"
    _seed_record(store)

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.rate_run",
            "no_such_run",
            "8",
            "--eval-store",
            str(store),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 1
    combined = result.stdout + result.stderr
    assert "no_such_run" in combined
    assert "Traceback" not in combined
    # store untouched: still only the seed record
    assert len(load_eval_set(store)) == 1


def test_rate_run_cli_works_from_pixelle_cwd(tmp_path: Path):
    store = tmp_path / "eval_store.jsonl"
    _seed_record(store)

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.rate_run",
            "run_a",
            "7.5",
            "--notes",
            "ổn — giữ nhịp cắt",
            "--eval-store",
            str(store),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr[-400:]
    payload = json.loads(result.stdout[result.stdout.index("{"):])
    assert payload["run_id"] == "run_a"
    assert payload["product"] == "snail_serum"
    assert payload["human_rating"] == 7.5
    assert Path(payload["store"]) == store

    records = load_eval_set(store)
    assert len(records) == 2
    assert records[1]["human_notes"] == "ổn — giữ nhịp cắt"
