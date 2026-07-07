from pathlib import Path

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.orchestrator.render_runner import run_render_attempts


def _renderable_capsule(product_context: dict | None = None) -> ContextCapsule:
    return ContextCapsule(
        task_intent="product_video_from_listing",
        product_context=product_context or {"video_plan": {"beats": []}},
    )


def _fail_if_called(*args, **kwargs):
    raise AssertionError("editor_finalize should not be called")


def test_render_runner_skips_when_user_did_not_request_render(tmp_path: Path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=False,
        editor_finalize=_fail_if_called,
    )

    assert status == "ready_to_render"
    assert attempts == [
        {
            "attempt": 0,
            "status": "skipped",
            "finding_code": "RENDER_NOT_REQUESTED",
            "fix_owner": "HumanGate",
            "action": "stop",
            "deterministic": True,
        }
    ]


def test_render_runner_does_not_call_editor_when_gate_blocks(tmp_path: Path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[{"code": "MISSING_REQUIRED_ASSET", "status": "pending"}],
        allow_render=True,
        editor_finalize=_fail_if_called,
    )

    assert status == "blocked"
    assert attempts[0]["finding_code"] == "MISSING_RENDER_GATE"
    assert attempts[0]["status"] == "skipped"


def test_render_runner_preserves_concept_gate_code_in_blocked_attempt_detail(
    tmp_path: Path,
):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[
            {
                "code": "CONCEPT_GATE_FAILED",
                "severity": "blocking",
                "message": "Concept gate failed; fix product-grounded concept before render.",
            }
        ],
        allow_render=True,
        editor_finalize=_fail_if_called,
    )

    assert status == "blocked"
    assert attempts[0]["finding_code"] == "MISSING_RENDER_GATE"
    assert "CONCEPT_GATE_FAILED" in attempts[0]["detail"]


def test_render_runner_preserves_paid_gate_code_in_blocked_attempt_detail(
    tmp_path: Path,
):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[
            {
                "code": "PAID_ASSET_APPROVAL_REQUIRED",
                "asset_id": "snail_native_koc_footage",
                "status": "pending",
            },
            {
                "code": "LISTING_VERIFICATION_REQUIRED",
                "status": "pending",
            },
        ],
        allow_render=True,
        editor_finalize=_fail_if_called,
    )

    assert status == "blocked"
    assert attempts[0]["finding_code"] == "MISSING_RENDER_GATE"
    assert "PAID_ASSET_APPROVAL_REQUIRED" in attempts[0]["detail"]
    assert "LISTING_VERIFICATION_REQUIRED" in attempts[0]["detail"]


def test_render_runner_calls_editor_when_gate_passes(tmp_path: Path):
    calls = []

    def fake_editor(data, **kwargs):
        calls.append((data, kwargs))
        return {
            "accepted": True,
            "video_segment_path": str(tmp_path / "out.mp4"),
        }

    status, attempts = run_render_attempts(
        capsule=_renderable_capsule({"video_plan": {"beats": []}}),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=fake_editor,
    )

    assert status == "rendered"
    assert calls
    assert calls[0][1]["out_path"] == str(tmp_path / "out.mp4")
    assert calls[0][1]["allow_llm_pass"] is False
    assert attempts[0]["finding_code"] == "EDITOR_FINALIZE_ACCEPTED"


def test_render_runner_passes_allow_llm_only_when_requested(tmp_path: Path):
    calls = []

    def fake_editor(data, **kwargs):
        calls.append(kwargs)
        return {
            "accepted": True,
            "video_segment_path": str(tmp_path / "out.mp4"),
        }

    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        allow_llm=True,
        editor_finalize=fake_editor,
    )

    assert status == "rendered"
    assert calls[0]["allow_llm_pass"] is True
    assert attempts[0]["deterministic"] is False


def test_render_runner_normalizes_free_text_editor_errors(tmp_path: Path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=lambda data, **kwargs: {
            "accepted": False,
            "error": "compliance blocked before render",
        },
        max_attempts=1,
    )

    assert status == "render_blocked"
    assert attempts[0]["finding_code"] == "COMPLIANCE_BLOCKED_BEFORE_RENDER"
    assert attempts[0]["detail"] == "compliance blocked before render"
    assert attempts[-1]["finding_code"] == "MAX_RENDER_ATTEMPTS_REACHED"
    assert attempts[-1]["attempt"] == 2


def test_render_runner_records_editor_exceptions_as_attempts(tmp_path: Path):
    def broken_editor(data, **kwargs):
        raise RuntimeError("renderer crashed")

    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=broken_editor,
        max_attempts=1,
    )

    assert status == "render_blocked"
    assert attempts[0]["finding_code"] == "EDITOR_FINALIZE_EXCEPTION"
    assert attempts[0]["detail"] == "renderer crashed"
    assert attempts[-1]["finding_code"] == "MAX_RENDER_ATTEMPTS_REACHED"


def test_render_runner_caps_failed_attempts_at_two(tmp_path: Path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=lambda data, **kwargs: {
            "accepted": False,
            "error": "audio failed",
        },
        max_attempts=2,
    )

    assert status == "render_blocked"
    assert len([a for a in attempts if a["status"] == "failed"]) == 2
    assert attempts[-1]["finding_code"] == "MAX_RENDER_ATTEMPTS_REACHED"
    assert attempts[-1]["attempt"] == 3
