from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class VisualBeat:
    id: str
    start_ms: int
    end_ms: int
    scene: str


@dataclass(frozen=True)
class VoiceoverLine:
    id: str
    beat_id: str
    text: str
    start_ms: int
    duration_ms: int


@dataclass(frozen=True)
class TimelineIssue:
    code: str
    severity: str
    line_id: str
    message: str


def validate_voiceover_timeline(
    beats: Sequence[VisualBeat],
    lines: Sequence[VoiceoverLine],
    max_overflow_ms: int = 0,
) -> list[TimelineIssue]:
    beat_by_id = {beat.id: beat for beat in beats}
    issues: list[TimelineIssue] = []

    for line in lines:
        beat = beat_by_id.get(line.beat_id)
        if beat is None:
            issues.append(
                TimelineIssue(
                    code="VO_BEAT_MISSING",
                    severity="error",
                    line_id=line.id,
                    message="Voiceover line has no matching visual beat.",
                )
            )
            continue

        line_end_ms = line.start_ms + line.duration_ms
        if line.start_ms < beat.start_ms or line_end_ms > beat.end_ms + max_overflow_ms:
            issues.append(
                TimelineIssue(
                    code="VO_LINE_OVERFLOWS_BEAT",
                    severity="error",
                    line_id=line.id,
                    message="Voiceover line does not fit inside its visual beat.",
                )
            )

    return issues
