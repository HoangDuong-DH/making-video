import json
import os
import subprocess
from dataclasses import replace
from pathlib import Path

from adas_domains.video_plan_authoring.eval_store import load_eval_set
from adas_domains.video_plan_authoring.eval_store import to_tasks
import pixelle_video.orchestrator.run_product_video as run_product_video_module
from pixelle_video.orchestrator.run_product_video import run_product_video


ROOT = Path(__file__).resolve().parents[2]


def _fail_if_called(*args, **kwargs):
    raise AssertionError("editor_finalize should not be called")


def test_run_product_video_writes_blocked_report_and_eval_seed(tmp_path: Path, cleanup_run_dir):
    cleanup_run_dir("test_run")
    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="test_run",
        eval_store_path=tmp_path / "eval_store.jsonl",
    )

    report_path = Path(report["paths"]["run_dir"]) / "report.json"
    capsule_path = Path(report["paths"]["run_dir"]) / "context_capsule.json"
    route_path = Path(report["paths"]["run_dir"]) / "routing_decision.json"

    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report_path.exists()
    assert capsule_path.exists()
    assert route_path.exists()
    assert report["eval_store_seed"]["human_rating"] is None

    records = load_eval_set(tmp_path / "eval_store.jsonl")
    assert len(records) == 1
    assert records[0]["brief"]["run_id"] == "test_run"
    assert records[0]["brief"]["product"] == "snail_serum"
    assert records[0]["brief"]["category_profile_id"] == "cosmetics_vn"
    assert records[0]["brief"]["category_profile"]["id"] == "cosmetics_vn"
    assert records[0]["brief"]["listing_visual_identity"]["palette"] == [
        "cream",
        "navy",
        "gold",
    ]
    assert records[0]["brief"]["quality_bar"]["visual_density"] == 4
    assert records[0]["brief"]["status"] == "blocked"
    assert records[0]["brief"]["human_gates"][0]["code"] == "PAID_ASSET_APPROVAL_REQUIRED"
    assert records[0]["brief"]["attempt_findings"] == ["MISSING_RENDER_GATE"]
    assert to_tasks(records)[0]["category_profile_id"] == "cosmetics_vn"


def test_eval_seed_contains_full_category_profile(tmp_path, cleanup_run_dir):
    cleanup_run_dir("category_seed")
    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="category_seed",
        eval_store_path=tmp_path / "eval.jsonl",
    )
    assert report["eval_store_seed"]["brief"]["category_profile"]["id"] == "cosmetics_vn"


def test_orchestrator_writes_concept_artifact(tmp_path, cleanup_run_dir):
    cleanup_run_dir("concept_run")
    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="concept_run",
        eval_store_path=tmp_path / "eval.jsonl",
    )

    concept_path = Path(report["paths"]["run_dir"]) / "concept.json"

    assert concept_path.exists()
    assert report["concept"]["taste_gate"]["status"] in {"passed", "pending"}


def test_concept_gate_failure_blocks_render(tmp_path, cleanup_run_dir, monkeypatch):
    cleanup_run_dir("concept_gate_failed")

    def failing_concept(capsule):
        return {
            "product_id": capsule.product_context["id"],
            "category_profile_id": capsule.product_context["category_profile_id"],
            "listing_read": "",
            "core_tension": "",
            "visual_world": "",
            "proof_source": "",
            "angle_name": "",
            "angle_rationale": "",
            "anti_template_checks": {
                "no_prior_project_as_standard": True,
                "product_grounded": False,
            },
            "taste_gate": {
                "status": "failed",
                "findings": ["listing_read is empty", "concept is not product-grounded"],
            },
        }

    monkeypatch.setattr(run_product_video_module, "build_concept_artifact", failing_concept)

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="concept_gate_failed",
        eval_store_path=tmp_path / "eval.jsonl",
        allow_render=True,
    )

    assert report["status"] == "blocked"
    assert any(gate["code"] == "CONCEPT_GATE_FAILED" for gate in report["human_gates"])
    assert report["render"]["status"] == "blocked"


def test_unknown_category_profile_becomes_human_gate(tmp_path, cleanup_run_dir, monkeypatch):
    cleanup_run_dir("unknown_category")

    original_builder = run_product_video_module.build_product_context_capsule

    def fake_builder(root, product_id):
        capsule = original_builder(root, product_id)
        product_context = dict(capsule.product_context)
        product_context["category_profile_id"] = "unknown_profile"
        product_context["category_profile_error"] = "unknown_profile"
        product_context.pop("category_profile", None)
        return replace(capsule, product_context=product_context)

    monkeypatch.setattr(
        run_product_video_module,
        "build_product_context_capsule",
        fake_builder,
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="unknown_category",
        eval_store_path=tmp_path / "eval.jsonl",
        allow_render=True,
    )

    assert report["status"] == "blocked"
    assert any(gate["code"] == "CATEGORY_PROFILE_UNKNOWN" for gate in report["human_gates"])
    assert report["render"]["status"] == "blocked"


def test_malformed_category_profile_becomes_human_gate(tmp_path, cleanup_run_dir, monkeypatch):
    cleanup_run_dir("malformed_category")

    original_builder = run_product_video_module.build_product_context_capsule

    def fake_builder(root, product_id):
        capsule = original_builder(root, product_id)
        product_context = dict(capsule.product_context)
        product_context["category_profile"] = {
            "id": "cosmetics_vn",
            "compliance_domain": "",
            "claim_posture": "",
            "required_human_gates": [],
            "bgm_registry": [],
            "asset_generation_policy": {"paid_i2v_allowed": True},
            "concept_requirements": "listing_read",
        }
        product_context["category_profile_error"] = "cosmetics_vn malformed"
        return replace(capsule, product_context=product_context)

    monkeypatch.setattr(
        run_product_video_module,
        "build_product_context_capsule",
        fake_builder,
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="malformed_category",
        eval_store_path=tmp_path / "eval.jsonl",
        allow_render=True,
    )

    assert report["status"] == "blocked"
    assert any(gate["code"] == "CATEGORY_PROFILE_UNKNOWN" for gate in report["human_gates"])
    assert report["render"]["status"] == "blocked"


def test_run_product_video_does_not_render_snail_when_blocked(tmp_path: Path, cleanup_run_dir):
    cleanup_run_dir("blocked_render_request")
    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="blocked_render_request",
        allow_render=True,
        eval_store_path=tmp_path / "eval_store.jsonl",
        editor_finalize=_fail_if_called,
    )

    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report["attempts"][0]["finding_code"] == "MISSING_RENDER_GATE"


def test_run_product_video_records_ready_attempt_when_render_not_requested(
    tmp_path: Path, cleanup_run_dir, monkeypatch
):
    cleanup_run_dir("ready_no_render")
    monkeypatch.setattr(
        "pixelle_video.orchestrator.run_product_video.human_gates_from_capsule",
        lambda capsule: [{"code": "ADAS_HUMAN_RATING_PENDING", "status": "pending"}],
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="ready_no_render",
        allow_render=False,
        eval_store_path=tmp_path / "eval_store.jsonl",
        editor_finalize=_fail_if_called,
    )

    assert report["status"] == "ready_to_render"
    assert report["render_allowed"] is True
    assert report["attempts"][0]["finding_code"] == "RENDER_NOT_REQUESTED"


def test_orchestrator_cli_works_from_pixelle_cwd(tmp_path: Path, cleanup_run_dir):
    cleanup_run_dir("cli_run")
    out_path = tmp_path / "snail.mp4"
    eval_path = tmp_path / "eval_store.jsonl"
    result = subprocess.run(
        [
            str(ROOT / "pixelle/.venv/Scripts/python.exe"),
            "-m",
            "pixelle_video.orchestrator.run_product_video",
            "--product",
            "snail_serum",
            "--out",
            str(out_path),
            "--run-id",
            "cli_run",
            "--eval-store",
            str(eval_path),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr[-400:]
    payload = json.loads(result.stdout[result.stdout.index("{") :])
    assert payload["run_id"] == "cli_run"
    assert "Serum Ốc Sên Beauty Visage" in result.stdout
    assert payload["status"] == "blocked"
    assert payload["human_gates"]
    assert Path(payload["paths"]["run_dir"]).exists()
