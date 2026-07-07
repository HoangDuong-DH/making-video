import json
import os
import subprocess
from pathlib import Path

import pixelle_video.orchestrator.approve_paid_asset as approve_module


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "pixelle" / ".venv" / "Scripts" / "python.exe"


def _option() -> dict:
    return {
        "provider": "runninghub_i2v",
        "tier": "seedance",
        "estimated_cost_usd": 3.0,
        "cache_key": "abc123",
        "approved_required": True,
    }


def test_record_paid_asset_approval_appends_and_matches_option(tmp_path: Path):
    ledger = tmp_path / "paid.jsonl"

    record = approve_module.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=_option(),
        approved_budget_usd=3.0,
        note="approved seedance",
        ledger_path=ledger,
    )
    with open(ledger, "a", encoding="utf-8") as handle:
        handle.write("{corrupt json\n")

    records = approve_module.load_approvals(ledger)
    approval = approve_module.latest_matching_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=_option(),
        ledger_path=ledger,
    )

    assert record["approved"] is True
    assert len(records) == 1
    assert approval is not None
    assert approval["approved_budget_usd"] == 3.0


def test_paid_asset_approval_rejects_stale_cache_key_or_low_budget(tmp_path: Path):
    ledger = tmp_path / "paid.jsonl"
    approve_module.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=_option(),
        approved_budget_usd=2.0,
        ledger_path=ledger,
    )

    assert approve_module.latest_matching_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=_option(),
        ledger_path=ledger,
    ) is None

    approve_module.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option={**_option(), "cache_key": "old"},
        approved_budget_usd=3.0,
        ledger_path=ledger,
    )

    assert approve_module.latest_matching_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=_option(),
        ledger_path=ledger,
    ) is None


def test_approve_paid_asset_cli_works_from_pixelle_cwd(tmp_path: Path):
    ledger = tmp_path / "paid.jsonl"

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.approve_paid_asset",
            "snail_serum",
            "snail_native_koc_footage",
            "--budget",
            "3.0",
            "--note",
            "duyet test",
            "--ledger",
            str(ledger),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr[-400:]
    payload = json.loads(result.stdout[result.stdout.index("{"):])
    assert payload["product_id"] == "snail_serum"
    assert payload["asset_id"] == "snail_native_koc_footage"
    assert payload["approved_budget_usd"] == 3.0
    assert Path(payload["ledger"]) == ledger


def test_approve_paid_asset_cli_rejects_non_paid_asset(tmp_path: Path):
    ledger = tmp_path / "paid.jsonl"

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.approve_paid_asset",
            "snail_serum",
            "snail_final_vo",
            "--budget",
            "3.0",
            "--ledger",
            str(ledger),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 1
    assert "not a paid generatable asset" in (result.stdout + result.stderr)
