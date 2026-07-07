"""Human-input CLI #2: verify_listing — append-only listing-verification ledger + gate wiring.

Amendment (docs/superpowers/specs/2026-07-04-product-authoring-guardrails-amendment.md, "Human Input CLI"):
`verify-listing <product_id>` records that the user verified listing facts/claims,
clearing the LISTING_VERIFICATION_REQUIRED gate WITHOUT mutating products.index.json
or historical run reports. Ledger is append-only JSONL, tolerant of corrupt lines.

Tests never touch the real ledger (pixelle/data/listing_verifications.jsonl):
they inject a tmp ledger via the `ledger_path` param or monkeypatch `default_ledger_path`.
"""
import json
import os
import subprocess
from pathlib import Path

import pixelle_video.orchestrator.verify_listing as verify_listing_module
from pixelle_video.orchestrator.run_product_video import run_product_video

ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "pixelle" / ".venv" / "Scripts" / "python.exe"


def test_record_verification_appends_and_load_is_tolerant(tmp_path: Path):
    ledger = tmp_path / "ledger.jsonl"

    record = verify_listing_module.record_verification(
        "snail_serum", note="đã đối chiếu listing thật", ledger_path=ledger
    )

    assert record["product_id"] == "snail_serum"
    assert record["verified"] is True
    assert record["note"] == "đã đối chiếu listing thật"
    assert record["ts"]  # isoformat timestamp

    # append-only: a second verification adds a line, never rewrites
    verify_listing_module.record_verification("snail_serum", note="lần 2", ledger_path=ledger)
    # tolerant of a corrupt line, like eval_store.load_eval_set
    with open(ledger, "a", encoding="utf-8") as handle:
        handle.write("{corrupt json\n")

    records = verify_listing_module.load_verifications(ledger)
    assert len(records) == 2
    assert records[0]["note"] == "đã đối chiếu listing thật"

    assert verify_listing_module.is_listing_verified("snail_serum", ledger_path=ledger) is True
    assert verify_listing_module.is_listing_verified("other_product", ledger_path=ledger) is False


def test_is_listing_verified_false_when_ledger_missing(tmp_path: Path):
    missing = tmp_path / "does_not_exist.jsonl"
    assert verify_listing_module.is_listing_verified("snail_serum", ledger_path=missing) is False


def test_verified_listing_clears_gate_but_paid_footage_still_blocks(
    tmp_path: Path, monkeypatch, cleanup_run_dir
):
    cleanup_run_dir("verify_gate_run")
    ledger = tmp_path / "ledger.jsonl"
    verify_listing_module.record_verification("snail_serum", note="ok", ledger_path=ledger)
    monkeypatch.setattr(
        verify_listing_module, "default_ledger_path", lambda root=None: ledger
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="verify_gate_run",
        eval_store_path=tmp_path / "eval.jsonl",
    )

    codes = [gate["code"] for gate in report["human_gates"]]
    assert "LISTING_VERIFICATION_REQUIRED" not in codes
    # still blocked by design: snail needs paid footage approval or supplied footage
    assert "PAID_ASSET_APPROVAL_REQUIRED" in codes
    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report["context_capsule"]["product_context"]["listing_verified"] is True


def test_unverified_listing_keeps_gate(tmp_path: Path, monkeypatch, cleanup_run_dir):
    cleanup_run_dir("unverified_gate_run")
    empty_ledger = tmp_path / "empty_ledger.jsonl"
    monkeypatch.setattr(
        verify_listing_module, "default_ledger_path", lambda root=None: empty_ledger
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="unverified_gate_run",
        eval_store_path=tmp_path / "eval.jsonl",
    )

    codes = [gate["code"] for gate in report["human_gates"]]
    assert "LISTING_VERIFICATION_REQUIRED" in codes
    assert report["context_capsule"]["product_context"]["listing_verified"] is False


def test_verify_listing_unknown_product_exits_1_cleanly(tmp_path: Path):
    ledger = tmp_path / "ledger.jsonl"

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.verify_listing",
            "no_such_product",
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
    combined = result.stdout + result.stderr
    assert "no_such_product" in combined
    assert "Traceback" not in combined
    # nothing appended for an unknown product
    assert not ledger.exists() or ledger.read_text(encoding="utf-8") == ""


def test_verify_listing_cli_works_from_pixelle_cwd(tmp_path: Path):
    ledger = tmp_path / "ledger.jsonl"

    result = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pixelle_video.orchestrator.verify_listing",
            "snail_serum",
            "--note",
            "đã kiểm tra tay listing Ốc Sên",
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
    assert payload["verified"] is True
    assert Path(payload["ledger"]) == ledger

    records = verify_listing_module.load_verifications(ledger)
    assert len(records) == 1
    assert records[0]["note"] == "đã kiểm tra tay listing Ốc Sên"
