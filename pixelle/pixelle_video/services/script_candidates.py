from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Sequence

from pixelle_video.services.compliance import lint as compliance_lint
from pixelle_video.services.pronunciation import (
    PronunciationRule,
    normalize_pronunciation,
)
from pixelle_video.services.vo_timeline import (
    VisualBeat,
    VoiceoverLine,
    validate_voiceover_timeline,
)


@dataclass(frozen=True)
class ScriptLine:
    id: str
    beat_id: str
    text: str
    start_ms: int
    duration_ms: int
    reason: str


@dataclass(frozen=True)
class ScriptCandidate:
    id: str
    lines: tuple[ScriptLine, ...]
    semantic_score: float = 0.0
    rationale: str = ""


@dataclass(frozen=True)
class CandidateIssue:
    code: str
    severity: str
    message: str
    line_id: str | None = None


@dataclass(frozen=True)
class CandidateScore:
    candidate_id: str
    score: float
    blocked: bool
    normalized: ScriptCandidate
    issues: tuple[CandidateIssue, ...]


def normalize_script_candidate(
    candidate: ScriptCandidate,
    rules: Sequence[PronunciationRule],
) -> ScriptCandidate:
    return replace(
        candidate,
        lines=tuple(
            replace(line, text=normalize_pronunciation(line.text, rules))
            for line in candidate.lines
        ),
    )


def _line_to_voiceover(line: ScriptLine) -> VoiceoverLine:
    return VoiceoverLine(
        id=line.id,
        beat_id=line.beat_id,
        text=line.text,
        start_ms=line.start_ms,
        duration_ms=line.duration_ms,
    )


def score_script_candidate(
    candidate: ScriptCandidate,
    beats: Sequence[VisualBeat],
    rules: Sequence[PronunciationRule] = (),
    error_penalty: float = 25.0,
    warning_penalty: float = 8.0,
) -> CandidateScore:
    normalized = normalize_script_candidate(candidate, rules)
    issues: list[CandidateIssue] = []

    if not normalized.lines:
        issues.append(
            CandidateIssue(
                code="SCRIPT_CANDIDATE_EMPTY",
                severity="error",
                message="Script candidate has no voiceover lines.",
            )
        )

    for line in normalized.lines:
        if not line.id.strip():
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_ID_MISSING",
                    severity="error",
                    message="Script line has no id.",
                    line_id=line.id,
                )
            )
        if not line.beat_id.strip():
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_BEAT_ID_MISSING",
                    severity="error",
                    message="Script line has no target beat id.",
                    line_id=line.id,
                )
            )
        if line.start_ms < 0:
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_START_INVALID",
                    severity="error",
                    message="Script line start_ms must be zero or greater.",
                    line_id=line.id,
                )
            )
        if line.duration_ms <= 0:
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_DURATION_INVALID",
                    severity="error",
                    message="Script line duration_ms must be greater than zero.",
                    line_id=line.id,
                )
            )
        if not line.text.strip():
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_TEXT_MISSING",
                    severity="error",
                    message="Script line has no text.",
                    line_id=line.id,
                )
            )
        if not line.reason.strip():
            issues.append(
                CandidateIssue(
                    code="SCRIPT_LINE_REASON_MISSING",
                    severity="error",
                    message="Script line has no alignment reason.",
                    line_id=line.id,
                )
            )

    timeline_issues = validate_voiceover_timeline(
        beats,
        tuple(_line_to_voiceover(line) for line in normalized.lines),
    )
    issues.extend(
        CandidateIssue(
            code=issue.code,
            severity=issue.severity,
            message=issue.message,
            line_id=issue.line_id,
        )
        for issue in timeline_issues
    )

    for line in normalized.lines:
        compliance = compliance_lint({"shots": [{"caption": line.text}]})
        issues.extend(
            CandidateIssue(
                code="COMPLIANCE_FLOOR",
                severity="error",
                message=message,
                line_id=line.id,
            )
            for message in compliance["errors"]
        )
        issues.extend(
            CandidateIssue(
                code="COMPLIANCE_WARNING",
                severity="warning",
                message=message,
                line_id=line.id,
            )
            for message in compliance["warnings"]
        )

    error_count = sum(1 for issue in issues if issue.severity == "error")
    warning_count = sum(1 for issue in issues if issue.severity == "warning")
    score = candidate.semantic_score - error_penalty * error_count - warning_penalty * warning_count

    return CandidateScore(
        candidate_id=candidate.id,
        score=score,
        blocked=error_count > 0,
        normalized=normalized,
        issues=tuple(issues),
    )


def select_best_candidate(scores: Sequence[CandidateScore]) -> CandidateScore | None:
    viable = [score for score in scores if not score.blocked]
    if not viable:
        return None
    return max(viable, key=lambda score: score.score)
