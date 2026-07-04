from __future__ import annotations

from typing import Mapping, Sequence

from pixelle_video.agents.contracts import (
    AgentIssue,
    AgentPlan,
    AgentStep,
    ContextCapsule,
    IssueOwnership,
    PatchAction,
)


def _step(name: str, reason: str) -> AgentStep:
    return AgentStep(name=name, reason=reason)


def _compliance_reason(product_context: Mapping[str, object]) -> str:
    category_profile = product_context.get("category_profile")
    compliance_domain = ""
    if isinstance(category_profile, Mapping):
        compliance_domain = str(category_profile.get("compliance_domain") or "").strip()
    if not compliance_domain:
        compliance_domain = str(product_context.get("compliance_domain") or "").strip()
    if compliance_domain:
        return f"Check VN claim safety for compliance_domain={compliance_domain}."
    return "Check VN claim safety for unknown compliance_domain; require human category-profile gate."


def route_agents(context: ContextCapsule) -> AgentPlan:
    risks: list[str] = []
    steps: list[AgentStep] = [
        _step("ContextReader", "Build or verify the context capsule.")
    ]

    if context.task_intent == "voiceover_existing_video":
        if not context.source_video.get("path"):
            risks.append("voiceover_existing_video missing source_video.path")
        if not context.visual_beats:
            steps.append(
                _step(
                    "VideoBeatAgent",
                    "Visual beats are missing and must be inferred before script alignment.",
                )
            )
        steps.extend(
            [
                _step("ScriptAgent", "Generate beat-aligned voiceover candidates."),
                _step("PronunciationAgent", "Normalize terms before TTS."),
                _step("AudioComposerAgent", "Place voiceover lines on the timeline."),
                _step("AudioQAAgent", "Check deterministic audio floors."),
                _step("RenderAgent", "Mux or render only from validated data."),
            ]
        )
    elif context.task_intent == "product_video_from_listing":
        if not context.product_context.get("listing_text"):
            risks.append("product_video_from_listing missing product_context.listing_text")
        if not context.assets:
            risks.append("product_video_from_listing missing assets")
        steps.extend(
            [
                _step("ListingReader", "Ground the brief in the listing."),
                _step("CreativeBriefAgent", "Create product-specific creative brief."),
                _step("VideoPlanAgent", "Author a data-only video plan."),
                _step("ComplianceJudge", _compliance_reason(context.product_context)),
                _step("RenderAgent", "Render only from validated plan data."),
                _step("QAAgent", "Run post-render QA evidence."),
            ]
        )
    elif context.task_intent == "render_fix":
        if not context.prior_outputs:
            risks.append("render_fix missing prior_outputs")
        steps.extend(
            [
                _step("QAAgent", "Read existing QA findings."),
                _step("RootCauseAgent", "Classify the failure source."),
                _step("PatchPlanner", "Plan deterministic or semantic patch ownership."),
                _step("RenderAgent", "Re-render after validated patch."),
            ]
        )
    else:
        risks.append(f"Unknown task_intent: {context.task_intent}")

    return AgentPlan(
        task_intent=context.task_intent,
        steps=tuple(steps),
        risks=tuple(risks),
    )


_OWNERS = {
    "AUDIO_STREAM_MISSING": ("AudioQAAgent", True, False),
    "AUDIO_SILENCE_GAP": ("AudioComposerAgent", True, False),
    "AUDIO_DURATION_MISMATCH": ("AudioComposerAgent", True, False),
    "AUDIO_SAMPLE_RATE": ("AudioQAAgent", True, False),
    "AUDIO_METADATA_INVALID": ("AudioQAAgent", True, False),
    "AUDIO_PEAK": ("AudioQAAgent", True, False),
    "VO_LINE_OVERFLOWS_BEAT": ("AudioComposerAgent", True, False),
    "VO_BEAT_MISSING": ("VideoBeatAgent", False, True),
    "SCRIPT_LINE_REASON_MISSING": ("ScriptAgent", False, True),
    "SCRIPT_LINE_TEXT_MISSING": ("ScriptAgent", False, True),
    "SCRIPT_LINE_ID_MISSING": ("ScriptAgent", False, True),
    "SCRIPT_LINE_BEAT_ID_MISSING": ("ScriptAgent", False, True),
    "SCRIPT_LINE_START_INVALID": ("ScriptAgent", False, True),
    "SCRIPT_LINE_DURATION_INVALID": ("ScriptAgent", False, True),
    "SCRIPT_CANDIDATE_EMPTY": ("ScriptAgent", False, True),
    "COMPLIANCE_FLOOR": ("ComplianceJudge", False, True),
    "COMPLIANCE_WARNING": ("ComplianceJudge", False, True),
}


def classify_issue_owner(issue: AgentIssue) -> IssueOwnership:
    owner, safe, semantic = _OWNERS.get(issue.code, ("RootCauseAgent", False, False))
    return IssueOwnership(
        code=issue.code,
        fix_owner=owner,
        safe_to_auto_run=safe,
        requires_semantic_retry=semantic,
    )


def plan_patch_actions(
    issues: Sequence[AgentIssue],
    attempts_by_code: Mapping[str, int] | None = None,
    max_attempts: int = 2,
) -> tuple[PatchAction, ...]:
    attempts_by_code = attempts_by_code or {}
    actions: list[PatchAction] = []

    for issue in issues:
        attempts = attempts_by_code.get(issue.code, 0)
        ownership = classify_issue_owner(issue)
        if attempts >= max_attempts:
            actions.append(
                PatchAction(
                    issue=issue,
                    fix_owner="RootCauseAgent",
                    action="stop",
                    safe_to_auto_run=False,
                    attempts=attempts,
                )
            )
            continue

        if ownership.safe_to_auto_run:
            action = "auto_patch"
        elif ownership.requires_semantic_retry:
            action = "semantic_retry"
        else:
            action = "root_cause"
        actions.append(
            PatchAction(
                issue=issue,
                fix_owner=ownership.fix_owner,
                action=action,
                safe_to_auto_run=ownership.safe_to_auto_run,
                attempts=attempts,
            )
        )

    return tuple(actions)
