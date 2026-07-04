from pixelle_video.agents.contracts import AgentIssue, ContextCapsule
from pixelle_video.agents.router import (
    classify_issue_owner,
    plan_patch_actions,
    route_agents,
)


def _names(plan):
    return [step.name for step in plan.steps]


def test_context_capsule_defaults_are_safe_empty_structures():
    capsule = ContextCapsule(task_intent="voiceover_existing_video")

    assert capsule.source_video == {}
    assert capsule.product_context == {}
    assert capsule.visual_beats == ()
    assert capsule.assets == ()


def test_voiceover_existing_video_routes_from_context_not_fixed_pipeline():
    context = ContextCapsule(
        task_intent="voiceover_existing_video",
        source_video={"path": "toy.mp4", "duration_ms": 58100},
        product_context={"product_type": "toy sensory cards"},
        visual_beats=(),
    )

    plan = route_agents(context)

    assert _names(plan) == [
        "ContextReader",
        "VideoBeatAgent",
        "ScriptAgent",
        "PronunciationAgent",
        "AudioComposerAgent",
        "AudioQAAgent",
        "RenderAgent",
    ]


def test_voiceover_existing_video_reports_missing_source_video_risk():
    plan = route_agents(ContextCapsule(task_intent="voiceover_existing_video"))

    assert "voiceover_existing_video missing source_video.path" in plan.risks


def test_voiceover_existing_video_skips_video_beat_agent_when_beats_exist():
    context = ContextCapsule(
        task_intent="voiceover_existing_video",
        source_video={"path": "toy.mp4"},
        visual_beats=({"start_ms": 0, "end_ms": 2000, "scene": "toy"},),
    )

    assert "VideoBeatAgent" not in _names(route_agents(context))


def test_listing_to_video_routes_listing_and_compliance_agents():
    context = ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={"listing_text": "Aloe cleanser", "product_type": "cosmetic"},
        assets=("hero.png",),
    )

    assert _names(route_agents(context)) == [
        "ContextReader",
        "ListingReader",
        "CreativeBriefAgent",
        "VideoPlanAgent",
        "ComplianceJudge",
        "RenderAgent",
        "QAAgent",
    ]


def test_listing_to_video_compliance_reason_uses_profile_domain():
    context = ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={
            "listing_text": "Sách vải kích thích thị giác zig zag",
            "category_profile": {
                "id": "baby_toys",
                "compliance_domain": "baby_toys",
            },
        },
        assets=("texture-book.png",),
    )

    plan = route_agents(context)
    reason = next(step.reason for step in plan.steps if step.name == "ComplianceJudge")

    assert "baby_toys" in reason
    assert "cosmetic" not in reason.lower()


def test_listing_to_video_compliance_reason_fails_closed_without_profile_domain():
    context = ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={"listing_text": "Unknown profile listing"},
        assets=("hero.png",),
    )

    plan = route_agents(context)
    reason = next(step.reason for step in plan.steps if step.name == "ComplianceJudge")

    assert "unknown" in reason.lower()
    assert "human" in reason.lower()


def test_listing_to_video_reports_missing_listing_context_risks():
    plan = route_agents(ContextCapsule(task_intent="product_video_from_listing"))

    assert "product_video_from_listing missing product_context.listing_text" in plan.risks
    assert "product_video_from_listing missing assets" in plan.risks


def test_render_fix_routes_to_root_cause_and_patch_planner():
    context = ContextCapsule(
        task_intent="render_fix",
        prior_outputs=("failed.mp4", "qa_report.json"),
    )

    assert _names(route_agents(context)) == [
        "ContextReader",
        "QAAgent",
        "RootCauseAgent",
        "PatchPlanner",
        "RenderAgent",
    ]


def test_render_fix_reports_missing_prior_outputs_risk():
    plan = route_agents(ContextCapsule(task_intent="render_fix"))

    assert "render_fix missing prior_outputs" in plan.risks


def test_unknown_intent_returns_risk_instead_of_guessing_pipeline():
    plan = route_agents(ContextCapsule(task_intent="surprise_task"))

    assert _names(plan) == ["ContextReader"]
    assert plan.risks == ("Unknown task_intent: surprise_task",)


def test_issue_ownership_routes_audio_silence_to_audio_composer():
    ownership = classify_issue_owner(
        AgentIssue("AUDIO_SILENCE_GAP", "error", "long silence")
    )

    assert ownership.fix_owner == "AudioComposerAgent"
    assert ownership.safe_to_auto_run is True


def test_issue_ownership_routes_missing_audio_stream_to_audio_qa():
    ownership = classify_issue_owner(
        AgentIssue("AUDIO_STREAM_MISSING", "error", "no audio")
    )

    assert ownership.fix_owner == "AudioQAAgent"
    assert ownership.safe_to_auto_run is True
    assert ownership.requires_semantic_retry is False


def test_issue_ownership_routes_compliance_to_semantic_judge():
    ownership = classify_issue_owner(
        AgentIssue("COMPLIANCE_FLOOR", "error", "unsafe claim", line_id="line_1")
    )

    assert ownership.fix_owner == "ComplianceJudge"
    assert ownership.safe_to_auto_run is False
    assert ownership.requires_semantic_retry is True


def test_patch_loop_stops_after_repeated_failures():
    actions = plan_patch_actions(
        (AgentIssue("AUDIO_SILENCE_GAP", "error", "still silent"),),
        attempts_by_code={"AUDIO_SILENCE_GAP": 2},
        max_attempts=2,
    )

    assert actions[0].action == "stop"
    assert actions[0].fix_owner == "RootCauseAgent"


def test_patch_loop_auto_patches_safe_deterministic_issue():
    actions = plan_patch_actions(
        (AgentIssue("AUDIO_PEAK", "error", "peak too high"),),
        attempts_by_code={"AUDIO_PEAK": 1},
        max_attempts=2,
    )

    assert actions[0].action == "auto_patch"
    assert actions[0].fix_owner == "AudioQAAgent"
    assert actions[0].safe_to_auto_run is True


def test_patch_loop_semantic_retries_script_issue():
    actions = plan_patch_actions(
        (AgentIssue("SCRIPT_LINE_TEXT_MISSING", "error", "empty text", line_id="l1"),)
    )

    assert actions[0].action == "semantic_retry"
    assert actions[0].fix_owner == "ScriptAgent"


def test_unknown_issue_routes_to_root_cause_agent():
    ownership = classify_issue_owner(
        AgentIssue("NEW_UNCLASSIFIED_FAILURE", "error", "unknown failure")
    )

    assert ownership.fix_owner == "RootCauseAgent"
    assert ownership.safe_to_auto_run is False
    assert ownership.requires_semantic_retry is False


def test_unknown_issue_patch_action_is_root_cause_not_semantic_retry():
    actions = plan_patch_actions(
        (AgentIssue("NEW_UNCLASSIFIED_FAILURE", "error", "unknown failure"),)
    )

    assert actions[0].action == "root_cause"
    assert actions[0].fix_owner == "RootCauseAgent"
