from pixelle_video.services.pronunciation import PronunciationRule
from pixelle_video.services.script_candidates import (
    ScriptCandidate,
    ScriptLine,
    normalize_script_candidate,
    score_script_candidate,
    select_best_candidate,
)
from pixelle_video.services.vo_timeline import VisualBeat


def test_normalizes_candidate_lines_before_tts():
    candidate = ScriptCandidate(
        id="natural",
        lines=(
            ScriptLine(
                id="line_1",
                beat_id="toy_grid",
                text="LALA VISUAL co 9 hinh/mat.",
                start_ms=44000,
                duration_ms=3000,
                reason="Doc dung ten the trong canh do choi.",
            ),
        ),
    )
    rules = (
        PronunciationRule("LALA VISUAL", "thẻ kích thích thị giác zig zag", ("ignore_case",)),
        PronunciationRule("9 hinh/mat", "chín hình trên một mặt", ("ignore_case",)),
    )

    normalized = normalize_script_candidate(candidate, rules)

    assert normalized.lines[0].text == "thẻ kích thích thị giác zig zag co chín hình trên một mặt."
    assert candidate.lines[0].text == "LALA VISUAL co 9 hinh/mat."


def test_scoring_blocks_candidate_when_line_overflows_beat():
    candidate = ScriptCandidate(
        id="late",
        semantic_score=95.0,
        lines=(
            ScriptLine(
                id="line_1",
                beat_id="toy_grid",
                text="Câu đọc quá dài.",
                start_ms=44500,
                duration_ms=5200,
                reason="Quá dài so với beat.",
            ),
        ),
    )
    beats = (VisualBeat("toy_grid", 44000, 49000, "toy grid"),)

    scored = score_script_candidate(candidate, beats)

    assert scored.blocked is True
    assert scored.score == 70.0
    assert [issue.code for issue in scored.issues] == ["VO_LINE_OVERFLOWS_BEAT"]


def test_scoring_blocks_candidate_with_compliance_floor_error():
    candidate = ScriptCandidate(
        id="unsafe_claim",
        semantic_score=90.0,
        lines=(
            ScriptLine(
                id="line_1",
                beat_id="safe_beat",
                text="Cam kết hiệu quả 100%.",
                start_ms=0,
                duration_ms=2000,
                reason="Unsafe sales claim.",
            ),
        ),
    )
    beats = (VisualBeat("safe_beat", 0, 4000, "product shot"),)

    scored = score_script_candidate(candidate, beats)

    assert scored.blocked is True
    assert any(issue.code == "COMPLIANCE_FLOOR" for issue in scored.issues)


def test_scoring_exposes_normalized_candidate_for_tts():
    candidate = ScriptCandidate(
        id="toy_term",
        semantic_score=70.0,
        lines=(
            ScriptLine(
                id="line_1",
                beat_id="toy_grid",
                text="lala visual có nhiều mảng tương phản.",
                start_ms=0,
                duration_ms=2000,
                reason="Tên sản phẩm cần đọc tiếng Việt.",
            ),
        ),
    )
    beats = (VisualBeat("toy_grid", 0, 3000, "toy grid"),)
    rules = (
        PronunciationRule("LALA VISUAL", "thẻ kích thích thị giác zig zag", ("ignore_case",)),
    )

    scored = score_script_candidate(candidate, beats, rules)

    assert scored.blocked is False
    assert scored.normalized.lines[0].text == "thẻ kích thích thị giác zig zag có nhiều mảng tương phản."


def test_scoring_blocks_candidate_line_without_reason():
    candidate = ScriptCandidate(
        id="no_reason",
        semantic_score=80.0,
        lines=(
            ScriptLine(
                id="line_1",
                beat_id="beat",
                text="Bé dễ chú ý hơn.",
                start_ms=0,
                duration_ms=1200,
                reason="",
            ),
        ),
    )
    beats = (VisualBeat("beat", 0, 3000, "toy page"),)

    scored = score_script_candidate(candidate, beats)

    assert scored.blocked is True
    assert any(issue.code == "SCRIPT_LINE_REASON_MISSING" for issue in scored.issues)


def test_scoring_blocks_candidate_with_invalid_line_schema():
    candidate = ScriptCandidate(
        id="bad_schema",
        semantic_score=85.0,
        lines=(
            ScriptLine(
                id="",
                beat_id="",
                text="Bé dễ chú ý hơn.",
                start_ms=-1,
                duration_ms=0,
                reason="needs schema validation",
            ),
        ),
    )
    beats = (VisualBeat("beat", 0, 3000, "toy page"),)

    scored = score_script_candidate(candidate, beats)

    assert scored.blocked is True
    codes = [issue.code for issue in scored.issues]
    assert "SCRIPT_LINE_ID_MISSING" in codes
    assert "SCRIPT_LINE_BEAT_ID_MISSING" in codes
    assert "SCRIPT_LINE_START_INVALID" in codes
    assert "SCRIPT_LINE_DURATION_INVALID" in codes


def test_compliance_floor_issue_keeps_line_id():
    candidate = ScriptCandidate(
        id="unsafe_claim",
        semantic_score=90.0,
        lines=(
            ScriptLine(
                id="line_unsafe",
                beat_id="safe_beat",
                text="Cam kết hiệu quả 100%.",
                start_ms=0,
                duration_ms=2000,
                reason="Unsafe sales claim.",
            ),
        ),
    )
    beats = (VisualBeat("safe_beat", 0, 4000, "product shot"),)

    scored = score_script_candidate(candidate, beats)

    compliance_issue = next(issue for issue in scored.issues if issue.code == "COMPLIANCE_FLOOR")
    assert compliance_issue.line_id == "line_unsafe"


def test_selection_prefers_highest_scoring_nonblocked_candidate():
    beats = (VisualBeat("beat", 0, 4000, "product shot"),)
    blocked = score_script_candidate(
        ScriptCandidate(
            id="blocked",
            semantic_score=100.0,
            lines=(
                ScriptLine(
                    id="l1",
                    beat_id="missing",
                    text="Hay mua ngay.",
                    start_ms=0,
                    duration_ms=1000,
                    reason="bad beat",
                ),
            ),
        ),
        beats,
    )
    safe = score_script_candidate(
        ScriptCandidate(
            id="safe",
            semantic_score=60.0,
            lines=(
                ScriptLine(
                    id="l2",
                    beat_id="beat",
                    text="Bé nhìn thấy màu sắc rõ hơn.",
                    start_ms=0,
                    duration_ms=1000,
                    reason="aligned",
                ),
            ),
        ),
        beats,
    )

    selected = select_best_candidate((blocked, safe))

    assert selected is safe


def test_selection_returns_none_when_every_candidate_is_blocked():
    beats = (VisualBeat("beat", 0, 1000, "short shot"),)
    blocked = score_script_candidate(
        ScriptCandidate(
            id="blocked",
            semantic_score=80.0,
            lines=(
                ScriptLine(
                    id="l1",
                    beat_id="beat",
                    text="Câu đọc bị tràn khỏi beat.",
                    start_ms=0,
                    duration_ms=2000,
                    reason="overflow",
                ),
            ),
        ),
        beats,
    )

    assert select_best_candidate((blocked,)) is None
