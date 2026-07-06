from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.orchestrator.reporting import render_allowed


EditorFinalize = Callable[..., Mapping[str, Any]]


def _attempt(
    *,
    attempt: int,
    status: str,
    finding_code: str,
    fix_owner: str,
    action: str,
    deterministic: bool,
    detail: str | None = None,
    render_path: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "attempt": attempt,
        "status": status,
        "finding_code": finding_code,
        "fix_owner": fix_owner,
        "action": action,
        "deterministic": deterministic,
    }
    if detail:
        payload["detail"] = detail
    if render_path:
        payload["render_path"] = render_path
    return payload


def _video_data_from_capsule(capsule: ContextCapsule) -> dict[str, Any]:
    product_context = dict(capsule.product_context)
    video_plan = product_context.get("video_plan")
    if isinstance(video_plan, Mapping):
        return dict(video_plan)
    native_data = product_context.get("native_data")
    if isinstance(native_data, Mapping):
        return dict(native_data)
    return {"beats": list(capsule.visual_beats)}


def _stable_failure_code(raw: Any) -> tuple[str, str | None]:
    if raw is None:
        return "EDITOR_FINALIZE_REJECTED", None
    detail = str(raw)
    normalized = detail.strip().lower().replace("_", " ")
    if "compliance" in normalized and "blocked" in normalized:
        return "COMPLIANCE_BLOCKED_BEFORE_RENDER", detail
    if "audio" in normalized:
        return "AUDIO_QA_FAILED", detail
    if "taste" in normalized:
        return "TASTE_QA_FAILED", detail
    if "render" in normalized:
        return "RENDER_FAILED", detail
    return "EDITOR_FINALIZE_REJECTED", detail


def run_render_attempts(
    *,
    capsule: ContextCapsule,
    output_path: Path,
    human_gates: Sequence[Mapping[str, str]],
    allow_render: bool = False,
    allow_llm: bool = False,
    editor_finalize: EditorFinalize | None = None,
    public_dir: Path | None = None,
    max_attempts: int = 2,
) -> tuple[str, list[dict[str, Any]]]:
    if not render_allowed(capsule, human_gates):
        blocking = ",".join(
            str(gate.get("code"))
            for gate in human_gates
            if gate.get("code")
            in {
                "CATEGORY_PROFILE_UNKNOWN",
                "CONCEPT_GATE_FAILED",
                "MISSING_REQUIRED_ASSET",
                "LISTING_VERIFICATION_REQUIRED",
                "AUTHORING_FAILED",
                "AUTHORING_OUTPUT_INVALID",
                "BEATS_RATIONALE_MISSING",
                "PALETTE_PROVENANCE_MISSING",
                "BGM_PROFILE_MISMATCH",
                "CLONE_SUSPECT",
                "ASSET_REFERENCE_INVALID",
                "VOICE_UNVERIFIED",
                "VO_COMPLIANCE_BLOCKED",
                "VO_GENERATION_FAILED",
            }
        )
        return (
            "blocked",
            [
                _attempt(
                    attempt=0,
                    status="skipped",
                    finding_code="MISSING_RENDER_GATE",
                    fix_owner="HumanGate",
                    action="stop",
                    deterministic=True,
                    detail=blocking,
                )
            ],
        )

    if not allow_render:
        return (
            "ready_to_render",
            [
                _attempt(
                    attempt=0,
                    status="skipped",
                    finding_code="RENDER_NOT_REQUESTED",
                    fix_owner="HumanGate",
                    action="stop",
                    deterministic=True,
                )
            ],
        )

    if editor_finalize is None:
        from pixelle_video.agents.editor import finalize as editor_finalize

    attempts: list[dict[str, Any]] = []
    data = _video_data_from_capsule(capsule)
    output_path = Path(output_path)
    public_dir_arg = str(public_dir) if public_dir else None

    for attempt_number in range(1, max_attempts + 1):
        try:
            result = editor_finalize(
                data,
                out_path=str(output_path),
                public_dir=public_dir_arg,
                allow_llm_pass=allow_llm,
            )
        except Exception as exc:
            result = {
                "accepted": False,
                "error_code": "EDITOR_FINALIZE_EXCEPTION",
                "error": str(exc),
            }
        render_path = result.get("video_segment_path")
        if result.get("accepted"):
            attempts.append(
                _attempt(
                    attempt=attempt_number,
                    status="accepted",
                    finding_code="EDITOR_FINALIZE_ACCEPTED",
                    fix_owner="RenderAgent",
                    action="render",
                    deterministic=not allow_llm,
                    render_path=str(render_path) if render_path else None,
                )
            )
            return "rendered", attempts

        if result.get("error_code"):
            finding_code = str(result["error_code"])
            detail = str(result.get("error", "")) or None
        else:
            finding_code, detail = _stable_failure_code(
                result.get("root_blocker") or result.get("error")
            )
        attempts.append(
            _attempt(
                attempt=attempt_number,
                status="failed",
                finding_code=finding_code,
                fix_owner="RenderAgent",
                action="retry" if attempt_number < max_attempts else "stop",
                deterministic=not allow_llm,
                detail=detail,
                render_path=str(render_path) if render_path else None,
            )
        )
        next_data = result.get("data")
        if isinstance(next_data, Mapping):
            data = dict(next_data)

    attempts.append(
        _attempt(
            attempt=max_attempts + 1,
            status="blocked",
            finding_code="MAX_RENDER_ATTEMPTS_REACHED",
            fix_owner="RootCauseAgent",
            action="stop",
            deterministic=True,
        )
    )
    return "render_blocked", attempts
