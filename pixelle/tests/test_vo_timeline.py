from pixelle_video.services.vo_timeline import (
    VisualBeat,
    VoiceoverLine,
    validate_voiceover_timeline,
)


def test_rejects_voiceover_line_that_outlives_its_visual_beat():
    beats = [
        VisualBeat(
            id="toy_grid",
            start_ms=44000,
            end_ms=49000,
            scene="toy fabric grid",
        )
    ]
    lines = [
        VoiceoverLine(
            id="vo_01",
            beat_id="toy_grid",
            text="Moi mat co chin hinh tren mot mat.",
            start_ms=44500,
            duration_ms=5200,
        )
    ]

    issues = validate_voiceover_timeline(beats, lines)

    assert [issue.code for issue in issues] == ["VO_LINE_OVERFLOWS_BEAT"]
    assert issues[0].line_id == "vo_01"


def test_rejects_voiceover_line_without_visual_beat():
    issues = validate_voiceover_timeline(
        beats=[],
        lines=[
            VoiceoverLine(
                id="vo_missing",
                beat_id="missing_beat",
                text="Do choi vai cho be.",
                start_ms=1000,
                duration_ms=1400,
            )
        ],
    )

    assert [issue.code for issue in issues] == ["VO_BEAT_MISSING"]
    assert issues[0].severity == "error"
