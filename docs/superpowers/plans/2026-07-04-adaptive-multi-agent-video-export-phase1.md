# Adaptive Multi-Agent Video Export Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the deterministic foundation for adaptive video export: pronunciation normalization, beat-aware voiceover timeline validation, and audio QA evidence.

**Architecture:** Phase 1 adds small, testable service modules under `pixelle/pixelle_video/services`. Semantic agents will later call these services, but this phase keeps the primitive layer deterministic and schema-like so no creative behavior is hardcoded in code.

**Tech Stack:** Python 3, pytest, ffmpeg/ffprobe output parsers, JSON pronunciation data, existing Pixelle package layout.

## Global Constraints

- Keep creative choices out of code; code may contain deterministic floors and primitives only.
- Output audio sample rate floor is `48000` Hz.
- Default maximum allowed silence gap is `700` ms.
- Final media duration tolerance is `100` ms.
- Every voiceover line must target a visual beat.
- Pronunciation replacements live in data files, not composer code.
- New behavior must be proven by tests that fail before implementation.
- Before completion, run targeted pytest and the root `verify.ps1` gate.

---

## File Structure

- Create `pixelle/pixelle_video/services/pronunciation.py`
  - Load JSON pronunciation rules and normalize text by applying data-driven replacements.
- Create `pixelle/pixelle_video/resources/pronunciation/vi_koc.json`
  - Seed Vietnamese KOC pronunciation rules, including the toy-video replacement.
- Create `pixelle/pixelle_video/services/vo_timeline.py`
  - Define `VisualBeat`, `VoiceoverLine`, and validation helpers for beat-linked VO plans.
- Create `pixelle/pixelle_video/services/audio_qa.py`
  - Parse `ffprobe`, `silencedetect`, and `volumedetect` output into deterministic QA issues.
- Create `pixelle/tests/test_pronunciation.py`
  - Regression tests for data-driven pronunciation replacement.
- Create `pixelle/tests/test_vo_timeline.py`
  - Unit tests for line-to-beat validation and duration overflow detection.
- Create `pixelle/tests/test_audio_qa.py`
  - Parser and report tests for sample rate, silence, loudness, and duration floors.

## Task 1: Data-Driven Pronunciation Normalizer

**Files:**
- Create: `pixelle/pixelle_video/services/pronunciation.py`
- Create: `pixelle/pixelle_video/resources/pronunciation/vi_koc.json`
- Test: `pixelle/tests/test_pronunciation.py`

**Interfaces:**
- Produces: `PronunciationRule(pattern: str, replacement: str, flags: list[str])`
- Produces: `load_pronunciation_rules(path: str | Path) -> list[PronunciationRule]`
- Produces: `normalize_pronunciation(text: str, rules: Sequence[PronunciationRule]) -> str`

- [x] **Step 1: Write the failing test**

```python
from pathlib import Path

from pixelle_video.services.pronunciation import (
    load_pronunciation_rules,
    normalize_pronunciation,
)


def test_replaces_toy_visual_term_from_data_file():
    rules_path = Path("pixelle/pixelle_video/resources/pronunciation/vi_koc.json")

    rules = load_pronunciation_rules(rules_path)
    normalized = normalize_pronunciation(
        "LALA VISUAL co the bi doc sai, hay noi ngan gon.",
        rules,
    )

    assert "thẻ kích thích thị giác zig zag" in normalized
    assert "LALA VISUAL" not in normalized
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_pronunciation.py::test_replaces_toy_visual_term_from_data_file -q`

Expected: FAIL with `ModuleNotFoundError` or missing function.

- [x] **Step 3: Write minimal implementation**

Create JSON:

```json
[
  {
    "pattern": "LALA VISUAL",
    "replacement": "thẻ kích thích thị giác zig zag",
    "flags": ["ignore_case"]
  },
  {
    "pattern": "9 hinh/mat",
    "replacement": "chin hinh tren mot mat",
    "flags": ["ignore_case"]
  }
]
```

Create Python module:

```python
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Sequence


@dataclass(frozen=True)
class PronunciationRule:
    pattern: str
    replacement: str
    flags: tuple[str, ...] = ()


def load_pronunciation_rules(path: str | Path) -> list[PronunciationRule]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        PronunciationRule(
            pattern=str(item["pattern"]),
            replacement=str(item["replacement"]),
            flags=tuple(item.get("flags", ())),
        )
        for item in data
    ]


def normalize_pronunciation(text: str, rules: Sequence[PronunciationRule]) -> str:
    normalized = text
    for rule in rules:
        re_flags = re.IGNORECASE if "ignore_case" in rule.flags else 0
        normalized = re.sub(re.escape(rule.pattern), rule.replacement, normalized, flags=re_flags)
    return normalized
```

- [x] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_pronunciation.py -q`

Expected: PASS.

## Task 2: Beat-Aware Voiceover Timeline Validation

**Files:**
- Create: `pixelle/pixelle_video/services/vo_timeline.py`
- Test: `pixelle/tests/test_vo_timeline.py`

**Interfaces:**
- Produces: `VisualBeat(id: str, start_ms: int, end_ms: int, scene: str)`
- Produces: `VoiceoverLine(id: str, beat_id: str, text: str, start_ms: int, duration_ms: int)`
- Produces: `TimelineIssue(code: str, severity: str, line_id: str, message: str)`
- Produces: `validate_voiceover_timeline(beats, lines, max_overflow_ms=0) -> list[TimelineIssue]`

- [x] **Step 1: Write the failing test**

```python
from pixelle_video.services.vo_timeline import (
    VisualBeat,
    VoiceoverLine,
    validate_voiceover_timeline,
)


def test_rejects_voiceover_line_that_outlives_its_visual_beat():
    beats = [VisualBeat(id="toy_grid", start_ms=44000, end_ms=49000, scene="toy fabric grid")]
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
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_vo_timeline.py::test_rejects_voiceover_line_that_outlives_its_visual_beat -q`

Expected: FAIL with `ModuleNotFoundError` or missing function.

- [x] **Step 3: Write minimal implementation**

```python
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
            issues.append(TimelineIssue("VO_BEAT_MISSING", "error", line.id, "Voiceover line has no matching visual beat."))
            continue
        line_end_ms = line.start_ms + line.duration_ms
        if line.start_ms < beat.start_ms or line_end_ms > beat.end_ms + max_overflow_ms:
            issues.append(TimelineIssue("VO_LINE_OVERFLOWS_BEAT", "error", line.id, "Voiceover line does not fit inside its visual beat."))
    return issues
```

- [x] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_vo_timeline.py -q`

Expected: PASS.

## Task 3: Audio QA Evidence Parsers

**Files:**
- Create: `pixelle/pixelle_video/services/audio_qa.py`
- Test: `pixelle/tests/test_audio_qa.py`

**Interfaces:**
- Produces: `AudioIssue(code: str, severity: str, message: str, start_ms: int | None = None, end_ms: int | None = None)`
- Produces: `parse_ffprobe_audio_streams(text: str) -> list[dict[str, str]]`
- Produces: `parse_silencedetect(text: str, max_gap_ms: int = 700) -> list[AudioIssue]`
- Produces: `parse_volumedetect(text: str, max_peak_db: float = -1.0) -> list[AudioIssue]`
- Produces: `check_audio_metadata(streams: Sequence[Mapping[str, str]], required_sample_rate: int = 48000) -> list[AudioIssue]`

- [x] **Step 1: Write the failing test**

```python
from pixelle_video.services.audio_qa import (
    check_audio_metadata,
    parse_ffprobe_audio_streams,
    parse_silencedetect,
    parse_volumedetect,
)


def test_flags_wrong_audio_sample_rate_from_ffprobe_output():
    streams = parse_ffprobe_audio_streams("codec_type=audio\nsample_rate=44100\nchannels=2\n")

    issues = check_audio_metadata(streams)

    assert [issue.code for issue in issues] == ["AUDIO_SAMPLE_RATE"]


def test_flags_silence_gap_over_floor():
    text = "silence_start: 44.50\nsilence_end: 45.40 | silence_duration: 0.90\n"

    issues = parse_silencedetect(text)

    assert [issue.code for issue in issues] == ["AUDIO_SILENCE_GAP"]
    assert issues[0].start_ms == 44500
    assert issues[0].end_ms == 45400


def test_flags_peak_above_limit():
    issues = parse_volumedetect("max_volume: -0.4 dB\n")

    assert [issue.code for issue in issues] == ["AUDIO_PEAK"]
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_audio_qa.py -q`

Expected: FAIL with `ModuleNotFoundError` or missing functions.

- [x] **Step 3: Write minimal implementation**

```python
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
        return [AudioIssue("AUDIO_STREAM_MISSING", "error", "No audio stream found.")]
    issues: list[AudioIssue] = []
    for stream in streams:
        if int(stream.get("sample_rate", "0")) != required_sample_rate:
            issues.append(AudioIssue("AUDIO_SAMPLE_RATE", "error", "Audio sample rate does not match required floor."))
    return issues


def parse_silencedetect(text: str, max_gap_ms: int = 700) -> list[AudioIssue]:
    issues: list[AudioIssue] = []
    starts = [float(value) for value in re.findall(r"silence_start:\s*([0-9.]+)", text)]
    ends = [float(value) for value in re.findall(r"silence_end:\s*([0-9.]+)", text)]
    for start, end in zip(starts, ends):
        duration_ms = int(round((end - start) * 1000))
        if duration_ms > max_gap_ms:
            issues.append(AudioIssue("AUDIO_SILENCE_GAP", "error", "Audio silence exceeds configured floor.", int(round(start * 1000)), int(round(end * 1000))))
    return issues


def parse_volumedetect(text: str, max_peak_db: float = -1.0) -> list[AudioIssue]:
    match = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", text)
    if not match:
        return []
    peak = float(match.group(1))
    if peak > max_peak_db:
        return [AudioIssue("AUDIO_PEAK", "error", "Audio peak exceeds configured ceiling.")]
    return []
```

- [x] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_audio_qa.py -q`

Expected: PASS.

## Task 4: Targeted and Full Verification

**Files:**
- Verify changed tests and root gate.

**Interfaces:**
- Consumes: all services and tests from Tasks 1-3.
- Produces: command evidence for final report.

- [x] **Step 1: Run targeted test group**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_pronunciation.py pixelle\tests\test_vo_timeline.py pixelle\tests\test_audio_qa.py -q
```

Expected: all new tests pass.

- [x] **Step 2: Run repository verification gate**

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
```

Expected: `VERIFY: GREEN`.

- [x] **Step 3: Review git diff**

Run:

```powershell
git diff -- pixelle/pixelle_video/services pixelle/tests pixelle/pixelle_video/resources/pronunciation docs/superpowers/plans/2026-07-04-adaptive-multi-agent-video-export-phase1.md
```

Expected: diff contains only Phase 1 plan, service modules, package pronunciation data, and tests.

## Self-Review

- Spec coverage: Phase 1 covers deterministic audio QA, timeline-aware VO validation, and pronunciation data. Router and semantic agents remain later phases by design.
- Placeholder scan: no placeholder work remains in this plan; every task includes file paths, interfaces, test command, expected failure, implementation shape, and pass command.
- Type consistency: function and dataclass names are consistent across task interfaces and test snippets.
