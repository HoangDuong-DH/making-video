from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Mapping, Sequence


@dataclass(frozen=True)
class AudioIssue:
    code: str
    severity: str
    message: str
    start_ms: int | None = None
    end_ms: int | None = None


def parse_ffprobe_audio_streams(text: str) -> list[dict[str, str]]:
    streams: list[dict[str, str]] = []
    current: dict[str, str] = {}

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line == "[STREAM]":
            current = {}
            continue
        if line == "[/STREAM]":
            if current.get("codec_type") == "audio":
                streams.append(current)
            current = {}
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            current[key] = value

    if current.get("codec_type") == "audio":
        streams.append(current)

    return streams


def check_audio_metadata(
    streams: Sequence[Mapping[str, str]],
    required_sample_rate: int = 48000,
) -> list[AudioIssue]:
    if not streams:
        return [
            AudioIssue(
                code="AUDIO_STREAM_MISSING",
                severity="error",
                message="No audio stream found.",
            )
        ]

    issues: list[AudioIssue] = []
    for stream in streams:
        try:
            sample_rate = int(stream.get("sample_rate", ""))
        except ValueError:
            issues.append(
                AudioIssue(
                    code="AUDIO_METADATA_INVALID",
                    severity="error",
                    message="Audio sample rate metadata is not numeric.",
                )
            )
            continue

        if sample_rate != required_sample_rate:
            issues.append(
                AudioIssue(
                    code="AUDIO_SAMPLE_RATE",
                    severity="error",
                    message="Audio sample rate does not match required floor.",
                )
            )
    return issues


def check_duration_match(
    video_duration_ms: int,
    audio_duration_ms: int,
    tolerance_ms: int = 100,
) -> list[AudioIssue]:
    drift_ms = abs(video_duration_ms - audio_duration_ms)
    if drift_ms <= tolerance_ms:
        return []
    return [
        AudioIssue(
            code="AUDIO_DURATION_MISMATCH",
            severity="error",
            message="Audio duration does not match video duration within tolerance.",
        )
    ]


def parse_silencedetect(
    text: str,
    max_gap_ms: int = 700,
    media_duration_ms: int | None = None,
) -> list[AudioIssue]:
    starts = [float(value) for value in re.findall(r"silence_start:\s*([0-9.]+)", text)]
    ends = [float(value) for value in re.findall(r"silence_end:\s*([0-9.]+)", text)]

    issues: list[AudioIssue] = []
    for start, end in zip(starts, ends):
        duration_ms = int(round((end - start) * 1000))
        if duration_ms > max_gap_ms:
            issues.append(
                AudioIssue(
                    code="AUDIO_SILENCE_GAP",
                    severity="error",
                    message="Audio silence exceeds configured floor.",
                    start_ms=int(round(start * 1000)),
                    end_ms=int(round(end * 1000)),
                )
            )

    if media_duration_ms is not None and len(starts) > len(ends):
        trailing_start_ms = int(round(starts[-1] * 1000))
        duration_ms = media_duration_ms - trailing_start_ms
        if duration_ms > max_gap_ms:
            issues.append(
                AudioIssue(
                    code="AUDIO_SILENCE_GAP",
                    severity="error",
                    message="Trailing audio silence exceeds configured floor.",
                    start_ms=trailing_start_ms,
                    end_ms=media_duration_ms,
                )
            )

    return issues


def parse_volumedetect(text: str, max_peak_db: float = -1.0) -> list[AudioIssue]:
    match = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", text)
    if not match:
        return []

    peak_db = float(match.group(1))
    if peak_db > max_peak_db:
        return [
            AudioIssue(
                code="AUDIO_PEAK",
                severity="error",
                message="Audio peak exceeds configured ceiling.",
            )
        ]
    return []
