import json
from pathlib import Path

from pixelle_video.agents.router import route_agents
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.reporting import (
    build_run_report,
    human_gates_from_capsule,
    render_allowed,
    write_json,
)


ROOT = Path(__file__).resolve().parents[2]


def test_human_gates_block_paid_footage_approval_but_not_generatable_vo():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    gates = human_gates_from_capsule(capsule)

    assert {
        "code": "PAID_ASSET_APPROVAL_REQUIRED",
        "asset_id": "snail_native_koc_footage",
        "status": "pending",
    } in gates
    assert not [gate for gate in gates if gate.get("asset_id") == "snail_final_vo"]
    assert render_allowed(capsule, gates) is False


def test_paid_asset_approval_changes_gate_to_generation_pending(tmp_path, monkeypatch):
    import pixelle_video.orchestrator.approve_paid_asset as approve_module

    ledger = tmp_path / "paid_asset_approvals.jsonl"
    monkeypatch.setattr(
        approve_module, "default_ledger_path", lambda root=None: ledger
    )
    approve_module.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option={
            "provider": "runninghub_i2v",
            "tier": "seedance",
            "estimated_cost_usd": 3.0,
            "cache_key": "e0bacae642b07c1f",
        },
        approved_budget_usd=3.0,
        ledger_path=ledger,
    )

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    gates = human_gates_from_capsule(capsule)
    codes = [gate["code"] for gate in gates]

    assert "PAID_ASSET_APPROVAL_REQUIRED" not in codes
    assert {
        "code": "PAID_ASSET_GENERATION_PENDING",
        "asset_id": "snail_native_koc_footage",
        "status": "pending",
    } in gates
    assert render_allowed(capsule, gates) is False


def test_build_run_report_records_absolute_paths_and_blocked_status(tmp_path: Path):
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    plan = route_agents(capsule)
    gates = human_gates_from_capsule(capsule)
    run_dir = tmp_path / "pixelle" / "runs" / "snail_serum" / "run_a"
    out_path = tmp_path / "snail.mp4"

    report = build_run_report(
        product_id="snail_serum",
        run_id="run_a",
        run_dir=run_dir,
        output_path=out_path,
        capsule=capsule,
        agent_plan=plan,
        human_gates=gates,
        eval_store_path=run_dir / "eval_store.jsonl",
        eval_record={"product": "snail_serum"},
    )

    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report["paths"]["run_dir"] == str(run_dir.resolve())
    assert report["paths"]["output_path"] == str(out_path.resolve())
    assert report["human_gates"] == gates


def test_write_json_creates_parent_and_preserves_vietnamese_text(tmp_path: Path):
    path = tmp_path / "run" / "report.json"

    write_json(path, {"display_name": "Serum Ốc Sên Beauty Visage"})

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["display_name"] == "Serum Ốc Sên Beauty Visage"
