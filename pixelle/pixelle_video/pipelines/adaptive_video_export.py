from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field, is_dataclass
from typing import Any, Mapping, Sequence

from pixelle_video.agents.contracts import (
    AgentIssue,
    AgentPlan,
    ContextCapsule,
    PatchAction,
)
from pixelle_video.agents.router import plan_patch_actions, route_agents
from pixelle_video.services.pronunciation import PronunciationRule
from pixelle_video.services.script_candidates import (
    CandidateScore,
    ScriptCandidate,
    score_script_candidate,
    select_best_candidate,
)
from pixelle_video.services.visual_beats import (
    FrameSample,
    VisualBeatCandidate,
    build_frame_extract_commands,
    beats_from_samples,
    compute_sample_times,
)
from pixelle_video.services.vo_timeline import VisualBeat


@dataclass(frozen=True)
class AdaptiveExportRequest:
    source_video: str
    video_duration_ms: int
    task_intent: str = "voiceover_existing_video"
    product_context: Mapping[str, Any] = field(default_factory=dict)
    visual_beats: tuple[VisualBeatCandidate, ...] = ()
    script_candidates: tuple[ScriptCandidate, ...] = ()
    pronunciation_rules: tuple[PronunciationRule, ...] = ()
    issues: tuple[AgentIssue, ...] = ()
    prior_outputs: tuple[str, ...] = ()
    assets: tuple[str, ...] = ()
    max_visual_samples: int = 6


@dataclass(frozen=True)
class AdaptiveExportReport:
    task_intent: str
    context: ContextCapsule
    agent_plan: AgentPlan
    visual_beats: tuple[VisualBeatCandidate, ...]
    candidate_scores: tuple[CandidateScore, ...]
    selected_candidate_id: str | None
    patch_actions: tuple[PatchAction, ...]
    blockers: tuple[str, ...]
    ready_to_render: bool
    evidence: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return _to_plain(self)


def _to_plain(value: Any) -> Any:
    if is_dataclass(value):
        return _to_plain(asdict(value))
    if isinstance(value, Mapping):
        return {key: _to_plain(item) for key, item in value.items()}
    if isinstance(value, tuple | list):
        return [_to_plain(item) for item in value]
    return value


def _candidate_to_timeline_beat(beat: VisualBeatCandidate) -> VisualBeat:
    return VisualBeat(
        id=beat.id,
        start_ms=beat.start_ms,
        end_ms=beat.end_ms,
        scene=beat.scene,
    )


def _ensure_visual_beats(
    request: AdaptiveExportRequest,
) -> tuple[tuple[VisualBeatCandidate, ...], bool, tuple[int, ...]]:
    if request.visual_beats:
        return request.visual_beats, True, tuple(beat.frame_time_ms for beat in request.visual_beats)

    sample_times = compute_sample_times(
        request.video_duration_ms,
        max_samples=request.max_visual_samples,
    )
    samples = tuple(
        FrameSample(
            index=index,
            time_ms=time_ms,
            path=f"frames/vb_{index:03d}.jpg",
        )
        for index, time_ms in enumerate(sample_times)
    )
    return beats_from_samples(samples, request.video_duration_ms), False, sample_times


def _score_candidates(
    candidates: Sequence[ScriptCandidate],
    visual_beats: Sequence[VisualBeatCandidate],
    rules: Sequence[PronunciationRule],
) -> tuple[CandidateScore, ...]:
    timeline_beats = tuple(_candidate_to_timeline_beat(beat) for beat in visual_beats)
    return tuple(
        score_script_candidate(candidate, timeline_beats, rules)
        for candidate in candidates
    )


def _candidate_issue_to_agent_issue(issue: Any) -> AgentIssue:
    return AgentIssue(
        code=issue.code,
        severity=issue.severity,
        message=issue.message,
        line_id=issue.line_id,
    )


def _collect_blockers(
    request: AdaptiveExportRequest,
    agent_plan: AgentPlan,
    candidate_scores: Sequence[CandidateScore],
    selected_candidate_id: str | None,
    visual_evidence_confirmed: bool,
) -> tuple[str, ...]:
    blockers: list[str] = list(agent_plan.risks)

    if not visual_evidence_confirmed:
        blockers.append("VISUAL_EVIDENCE_UNCONFIRMED")

    if not request.script_candidates:
        blockers.append("SCRIPT_CANDIDATE_MISSING")
    elif selected_candidate_id is None:
        blockers.append("SCRIPT_CANDIDATE_BLOCKED")

    blocking_scores = (
        tuple(score for score in candidate_scores if score.candidate_id == selected_candidate_id)
        if selected_candidate_id
        else tuple(candidate_scores)
    )
    for score in blocking_scores:
        blockers.extend(issue.code for issue in score.issues if issue.severity == "error")

    return tuple(dict.fromkeys(blockers))


def plan_adaptive_export(request: AdaptiveExportRequest) -> AdaptiveExportReport:
    visual_beats, visual_evidence_confirmed, sample_times = _ensure_visual_beats(request)
    context = ContextCapsule(
        task_intent=request.task_intent,
        source_video={
            "path": request.source_video,
            "duration_ms": request.video_duration_ms,
        },
        product_context=request.product_context,
        visual_beats=(
            tuple(beat.to_dict() for beat in visual_beats)
            if visual_evidence_confirmed
            else ()
        ),
        assets=request.assets,
        prior_outputs=request.prior_outputs,
    )
    agent_plan = route_agents(context)
    candidate_scores = _score_candidates(
        request.script_candidates,
        visual_beats,
        request.pronunciation_rules,
    )
    selected = select_best_candidate(candidate_scores)
    selected_candidate_id = selected.candidate_id if selected else None

    issue_source_scores = (
        tuple(score for score in candidate_scores if score.candidate_id == selected_candidate_id)
        if selected_candidate_id
        else tuple(candidate_scores)
    )
    candidate_issues = tuple(
        _candidate_issue_to_agent_issue(issue)
        for score in issue_source_scores
        for issue in score.issues
        if issue.severity == "error"
    )
    patch_actions = plan_patch_actions((*request.issues, *candidate_issues))
    blockers = _collect_blockers(
        request,
        agent_plan,
        candidate_scores,
        selected_candidate_id,
        visual_evidence_confirmed,
    )
    ready_to_render = bool(selected_candidate_id) and not blockers and not patch_actions

    evidence = {
        "visual_beat_count": len(visual_beats),
        "visual_evidence_confirmed": visual_evidence_confirmed,
        "sample_times_ms": sample_times,
        "frame_extract_commands": build_frame_extract_commands(
            request.source_video,
            sample_times,
            "frames",
        ),
        "candidate_count": len(request.script_candidates),
        "selected_candidate_id": selected_candidate_id,
        "patch_action_count": len(patch_actions),
    }
    return AdaptiveExportReport(
        task_intent=request.task_intent,
        context=context,
        agent_plan=agent_plan,
        visual_beats=visual_beats,
        candidate_scores=candidate_scores,
        selected_candidate_id=selected_candidate_id,
        patch_actions=patch_actions,
        blockers=blockers,
        ready_to_render=ready_to_render,
        evidence=evidence,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan an adaptive multi-agent video export.")
    parser.add_argument("--source-video", required=True)
    parser.add_argument("--duration-ms", required=True, type=int)
    parser.add_argument("--task-intent", default="voiceover_existing_video")
    parser.add_argument("--max-visual-samples", default=6, type=int)
    args = parser.parse_args(argv)

    report = plan_adaptive_export(
        AdaptiveExportRequest(
            source_video=args.source_video,
            video_duration_ms=args.duration_ms,
            task_intent=args.task_intent,
            max_visual_samples=args.max_visual_samples,
        )
    )
    print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
