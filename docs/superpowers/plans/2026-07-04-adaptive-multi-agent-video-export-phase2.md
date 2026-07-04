# Adaptive Multi-Agent Video Export Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add ScriptAgent candidate contracts and deterministic pre-TTS scoring so the pipeline can normalize pronunciation, reject timing/claim risks, and choose the best candidate before rendering audio.

**Architecture:** Phase 2 adds one pure service module that sits between semantic script generation and deterministic TTS/render. It does not generate creative copy itself; agents provide candidate data, while this layer normalizes text from data files, validates beat fit, applies compliance floor evidence, scores candidates, and selects a non-blocked winner.

**Tech Stack:** Python 3, dataclasses, pytest, existing `pronunciation`, `vo_timeline`, and `compliance` services.

## Global Constraints

- Keep creative choices out of code; code may contain deterministic floors and primitives only.
- Script candidates must preserve beat alignment: every line has a target beat, target duration, and reason.
- Pronunciation replacements live in data files, not composer code.
- Candidate scoring happens before TTS.
- Deterministic QA errors can block a candidate even if semantic score is high.
- Compliance floor remains fail-closed for unambiguous prohibited claims.
- New behavior must be proven by tests that fail before implementation.
- Before completion, run targeted pytest and the root `verify.ps1` gate.

---

## File Structure

- Create `pixelle/pixelle_video/services/script_candidates.py`
  - Define ScriptAgent output dataclasses and scoring/selection helpers.
- Create `pixelle/tests/test_script_candidates.py`
  - Unit tests for pronunciation normalization, timeline blocking, compliance blocking, and candidate selection.
- Modify `docs/superpowers/plans/2026-07-04-adaptive-multi-agent-video-export-phase2.md`
  - Track execution status after implementation.

## Task 1: Candidate Schema and Pronunciation Preparation

**Files:**
- Create: `pixelle/pixelle_video/services/script_candidates.py`
- Test: `pixelle/tests/test_script_candidates.py`

**Interfaces:**
- Consumes: `PronunciationRule`, `normalize_pronunciation`
- Produces: `ScriptLine(id: str, beat_id: str, text: str, start_ms: int, duration_ms: int, reason: str)`
- Produces: `ScriptCandidate(id: str, lines: tuple[ScriptLine, ...], semantic_score: float = 0.0, rationale: str = "")`
- Produces: `normalize_script_candidate(candidate: ScriptCandidate, rules: Sequence[PronunciationRule]) -> ScriptCandidate`

- [x] **Step 1: Write the failing test**

```python
from pixelle_video.services.pronunciation import PronunciationRule
from pixelle_video.services.script_candidates import (
    ScriptCandidate,
    ScriptLine,
    normalize_script_candidate,
)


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
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py::test_normalizes_candidate_lines_before_tts -q`

Expected: FAIL with `ModuleNotFoundError` or missing function.

- [x] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Sequence

from pixelle_video.services.pronunciation import PronunciationRule, normalize_pronunciation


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
```

- [x] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py::test_normalizes_candidate_lines_before_tts -q`

Expected: PASS.

## Task 2: Deterministic Candidate Scoring

**Files:**
- Modify: `pixelle/pixelle_video/services/script_candidates.py`
- Test: `pixelle/tests/test_script_candidates.py`

**Interfaces:**
- Consumes: `VisualBeat`, `VoiceoverLine`, `validate_voiceover_timeline`
- Consumes: `compliance.lint`
- Produces: `CandidateIssue(code: str, severity: str, message: str, line_id: str | None = None)`
- Produces: `CandidateScore(candidate_id: str, score: float, blocked: bool, normalized: ScriptCandidate, issues: tuple[CandidateIssue, ...])`
- Produces: `score_script_candidate(candidate, beats, rules=(), error_penalty=25.0, warning_penalty=8.0) -> CandidateScore`

- [x] **Step 1: Write the failing tests**

```python
from pixelle_video.services.script_candidates import (
    ScriptCandidate,
    ScriptLine,
    score_script_candidate,
)
from pixelle_video.services.vo_timeline import VisualBeat


def test_scoring_blocks_candidate_when_line_overflows_beat():
    candidate = ScriptCandidate(
        id="late",
        semantic_score=95.0,
        lines=(
            ScriptLine("line_1", "toy_grid", "Cau doc qua dai.", 44500, 5200, "Qua dai so voi beat."),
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
            ScriptLine("line_1", "safe_beat", "Cam ket hieu qua 100%.", 0, 2000, "Unsafe sales claim."),
        ),
    )
    beats = (VisualBeat("safe_beat", 0, 4000, "product shot"),)

    scored = score_script_candidate(candidate, beats)

    assert scored.blocked is True
    assert any(issue.code == "COMPLIANCE_FLOOR" for issue in scored.issues)
```

- [x] **Step 2: Run tests to verify they fail**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py -q`

Expected: FAIL with missing scoring symbols.

- [x] **Step 3: Write minimal implementation**

```python
from pixelle_video.services.compliance import lint as compliance_lint
from pixelle_video.services.vo_timeline import (
    VisualBeat,
    VoiceoverLine,
    validate_voiceover_timeline,
)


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

    timeline = validate_voiceover_timeline(
        beats,
        tuple(_line_to_voiceover(line) for line in normalized.lines),
    )
    issues.extend(
        CandidateIssue(issue.code, issue.severity, issue.message, issue.line_id)
        for issue in timeline
    )

    compliance = compliance_lint({"shots": [{"caption": line.text} for line in normalized.lines]})
    issues.extend(CandidateIssue("COMPLIANCE_FLOOR", "error", msg) for msg in compliance["errors"])
    issues.extend(CandidateIssue("COMPLIANCE_WARNING", "warning", msg) for msg in compliance["warnings"])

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
```

- [x] **Step 4: Run tests to verify they pass**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py -q`

Expected: PASS.

## Task 3: Candidate Selection

**Files:**
- Modify: `pixelle/pixelle_video/services/script_candidates.py`
- Test: `pixelle/tests/test_script_candidates.py`

**Interfaces:**
- Consumes: `CandidateScore`
- Produces: `select_best_candidate(scores: Sequence[CandidateScore]) -> CandidateScore | None`

- [x] **Step 1: Write the failing test**

```python
from pixelle_video.services.script_candidates import select_best_candidate


def test_selection_prefers_highest_scoring_nonblocked_candidate():
    beats = (VisualBeat("beat", 0, 4000, "product shot"),)
    blocked = score_script_candidate(
        ScriptCandidate("blocked", (ScriptLine("l1", "missing", "Hay mua ngay.", 0, 1000, "bad beat"),), 100.0),
        beats,
    )
    safe = score_script_candidate(
        ScriptCandidate("safe", (ScriptLine("l2", "beat", "Be nhin thay mau sac ro hon.", 0, 1000, "aligned"),), 60.0),
        beats,
    )

    selected = select_best_candidate((blocked, safe))

    assert selected is safe
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py::test_selection_prefers_highest_scoring_nonblocked_candidate -q`

Expected: FAIL with missing `select_best_candidate`.

- [x] **Step 3: Write minimal implementation**

```python
def select_best_candidate(scores: Sequence[CandidateScore]) -> CandidateScore | None:
    viable = [score for score in scores if not score.blocked]
    if not viable:
        return None
    return max(viable, key=lambda score: score.score)
```

- [x] **Step 4: Run tests to verify they pass**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_script_candidates.py -q`

Expected: PASS.

## Task 4: Targeted and Full Verification

**Files:**
- Verify changed tests and root gate.

**Interfaces:**
- Consumes: Phase 1 services plus Phase 2 script candidate service.
- Produces: command evidence for final report.

- [x] **Step 1: Run Phase 1 + Phase 2 targeted tests**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_pronunciation.py pixelle\tests\test_vo_timeline.py pixelle\tests\test_audio_qa.py pixelle\tests\test_script_candidates.py -q
```

Expected: all targeted tests pass.

- [x] **Step 2: Run repository verification gate**

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
```

Expected: `VERIFY: GREEN`.

- [x] **Step 3: Review git status for scoped changes**

Run:

```powershell
git status --short docs/superpowers/plans pixelle/pixelle_video/services pixelle/pixelle_video/resources pixelle/tests
```

Expected: Phase 1 files remain, Phase 2 adds only the plan, `script_candidates.py`, and `test_script_candidates.py`.

## Self-Review

- Spec coverage: Phase 2 covers ScriptAgent output schema, pronunciation before TTS, deterministic pre-TTS scoring, and non-blocked candidate selection. Full router/orchestration remains Phase 3 by design.
- Placeholder scan: no placeholder work remains; each task includes exact files, interfaces, tests, commands, and expected outcomes.
- Type consistency: `ScriptLine`, `ScriptCandidate`, `CandidateIssue`, `CandidateScore`, `score_script_candidate`, and `select_best_candidate` are used consistently across tasks.
