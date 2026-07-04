from pixelle_video.pipelines.adaptive_video_export import (
    AdaptiveExportRequest,
    plan_adaptive_export,
)
from pixelle_video.services.pronunciation import PronunciationRule
from pixelle_video.services.script_candidates import ScriptCandidate, ScriptLine
from pixelle_video.services.visual_beats import VisualBeatCandidate


def test_adaptive_export_report_selects_safe_candidate_and_routes_agents():
    request = AdaptiveExportRequest(
        source_video="toy.mp4",
        video_duration_ms=4000,
        task_intent="voiceover_existing_video",
        visual_beats=(
            VisualBeatCandidate(
                id="beat_1",
                start_ms=0,
                end_ms=4000,
                scene="toy page",
                frame_time_ms=2000,
                frame_path="frames/vb_000.jpg",
            ),
        ),
        script_candidates=(
            ScriptCandidate(
                id="safe",
                semantic_score=80.0,
                lines=(
                    ScriptLine(
                        id="line_1",
                        beat_id="beat_1",
                        text="LALA VISUAL has contrast.",
                        start_ms=0,
                        duration_ms=1500,
                        reason="Matches the toy page.",
                    ),
                ),
            ),
        ),
        pronunciation_rules=(
            PronunciationRule("LALA VISUAL", "the kich thich thi giac zig zag", ("ignore_case",)),
        ),
    )

    report = plan_adaptive_export(request)

    assert report.ready_to_render is True
    assert report.selected_candidate_id == "safe"
    assert report.agent_plan.steps[0].name == "ContextReader"
    assert report.candidate_scores[0].normalized.lines[0].text.startswith("the kich thich")


def test_adaptive_export_report_generates_visual_beats_when_missing():
    request = AdaptiveExportRequest(
        source_video="toy.mp4",
        video_duration_ms=6000,
        task_intent="voiceover_existing_video",
        max_visual_samples=3,
    )

    report = plan_adaptive_export(request)

    assert [beat.frame_time_ms for beat in report.visual_beats] == [1000, 3000, 5000]
    assert report.ready_to_render is False
    assert "SCRIPT_CANDIDATE_MISSING" in report.blockers


def test_adaptive_export_report_plans_patch_actions_for_blocked_candidate():
    request = AdaptiveExportRequest(
        source_video="toy.mp4",
        video_duration_ms=4000,
        task_intent="voiceover_existing_video",
        visual_beats=(
            VisualBeatCandidate(
                id="beat_1",
                start_ms=0,
                end_ms=1000,
                scene="toy page",
                frame_time_ms=500,
                frame_path="frames/vb_000.jpg",
            ),
        ),
        script_candidates=(
            ScriptCandidate(
                id="overflow",
                semantic_score=90.0,
                lines=(
                    ScriptLine(
                        id="line_1",
                        beat_id="beat_1",
                        text="This line is too long for the beat.",
                        start_ms=0,
                        duration_ms=2000,
                        reason="Overflow regression.",
                    ),
                ),
            ),
        ),
    )

    report = plan_adaptive_export(request)

    assert report.ready_to_render is False
    assert report.patch_actions[0].fix_owner == "AudioComposerAgent"
    assert report.patch_actions[0].action == "auto_patch"


def test_adaptive_export_ignores_rejected_candidate_errors_for_readiness():
    request = AdaptiveExportRequest(
        source_video="toy.mp4",
        video_duration_ms=4000,
        task_intent="voiceover_existing_video",
        visual_beats=(
            VisualBeatCandidate(
                id="beat_1",
                start_ms=0,
                end_ms=4000,
                scene="toy page",
                frame_time_ms=2000,
                frame_path="frames/vb_000.jpg",
            ),
        ),
        script_candidates=(
            ScriptCandidate(
                id="blocked",
                semantic_score=95.0,
                lines=(
                    ScriptLine(
                        id="line_1",
                        beat_id="beat_1",
                        text="This blocked line overflows the beat.",
                        start_ms=0,
                        duration_ms=5000,
                        reason="Rejected draft.",
                    ),
                ),
            ),
            ScriptCandidate(
                id="safe",
                semantic_score=70.0,
                lines=(
                    ScriptLine(
                        id="line_2",
                        beat_id="beat_1",
                        text="Soft contrast for play time.",
                        start_ms=0,
                        duration_ms=1500,
                        reason="Fits the visual beat.",
                    ),
                ),
            ),
        ),
    )

    report = plan_adaptive_export(request)

    assert report.selected_candidate_id == "safe"
    assert report.ready_to_render is True
    assert report.patch_actions == ()
    assert "VO_LINE_OVERFLOWS_BEAT" not in report.blockers


def test_adaptive_export_generated_beats_require_visual_evidence_confirmation():
    request = AdaptiveExportRequest(
        source_video="toy.mp4",
        video_duration_ms=4000,
        task_intent="voiceover_existing_video",
        max_visual_samples=1,
        script_candidates=(
            ScriptCandidate(
                id="safe",
                semantic_score=70.0,
                lines=(
                    ScriptLine(
                        id="line_1",
                        beat_id="beat_1",
                        text="Soft contrast for play time.",
                        start_ms=0,
                        duration_ms=1500,
                        reason="Fits generated timing.",
                    ),
                ),
            ),
        ),
    )

    report = plan_adaptive_export(request)

    assert [step.name for step in report.agent_plan.steps] == [
        "ContextReader",
        "VideoBeatAgent",
        "ScriptAgent",
        "PronunciationAgent",
        "AudioComposerAgent",
        "AudioQAAgent",
        "RenderAgent",
    ]
    assert report.selected_candidate_id == "safe"
    assert report.ready_to_render is False
    assert "VISUAL_EVIDENCE_UNCONFIRMED" in report.blockers


def test_adaptive_export_report_serializes_to_dict():
    report = plan_adaptive_export(
        AdaptiveExportRequest(
            source_video="toy.mp4",
            video_duration_ms=6000,
            task_intent="voiceover_existing_video",
            max_visual_samples=2,
        )
    )

    data = report.to_dict()

    assert data["task_intent"] == "voiceover_existing_video"
    assert data["visual_beats"][0]["id"] == "beat_1"
    assert "ready_to_render" in data
