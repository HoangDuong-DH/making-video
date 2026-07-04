# Adaptive Multi-Agent Video Export Phase 3 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add context-based TaskRouter contracts plus issue ownership and patch-loop planning so the adaptive export flow can choose the right agent set and route failures back to the right owner.

**Architecture:** Phase 3 introduces a small orchestration primitive layer under `pixelle/pixelle_video/agents`. It does not execute LLM calls or render media; it converts a context capsule into an `AgentPlan`, classifies deterministic issues by owner, and produces patch actions with retry limits.

**Tech Stack:** Python 3, dataclasses, pytest, existing Phase 1/2 issue code conventions.

## Global Constraints

- Keep creative choices out of code; code may contain deterministic floors and primitives only.
- TaskRouter must choose based on the context capsule, not a fixed pipeline.
- Agent output must be schema-valid before later phases consume it.
- Deterministic QA errors can block or reroute a candidate even if semantic score is high.
- Auto-patch only deterministic issues; semantic rewrite issues must be routed to semantic owners.
- Stop after repeated failures and report the root cause.
- New behavior must be proven by tests that fail before implementation.
- Before completion, run targeted pytest and the root `verify.ps1` gate.

---

## File Structure

- Create `pixelle/pixelle_video/agents/contracts.py`
  - Define context capsule, agent plan, issue, ownership, and patch-action dataclasses.
- Create `pixelle/pixelle_video/agents/router.py`
  - Choose agent sets from context and classify issue ownership.
- Create `pixelle/tests/test_agent_router.py`
  - Unit tests for context routing, issue ownership, and patch-loop stop behavior.
- Modify `docs/superpowers/plans/2026-07-04-adaptive-multi-agent-video-export-phase3.md`
  - Track execution status after implementation.

## Task 1: Context Capsule and Agent Plan Contracts

**Files:**
- Create: `pixelle/pixelle_video/agents/contracts.py`
- Test: `pixelle/tests/test_agent_router.py`

**Interfaces:**
- Produces: `ContextCapsule(task_intent: str, source_video: Mapping[str, Any] | None = None, product_context: Mapping[str, Any] | None = None, visual_beats: tuple[Any, ...] = (), audio_constraints: Mapping[str, Any] | None = None, quality_bar: Mapping[str, Any] | None = None, assets: tuple[str, ...] = (), prior_outputs: tuple[str, ...] = ())`
- Produces: `AgentStep(name: str, reason: str, required: bool = True)`
- Produces: `AgentPlan(task_intent: str, steps: tuple[AgentStep, ...], risks: tuple[str, ...] = ())`

- [x] **Step 1: Write the failing test**

```python
from pixelle_video.agents.contracts import ContextCapsule


def test_context_capsule_defaults_are_safe_empty_structures():
    capsule = ContextCapsule(task_intent="voiceover_existing_video")

    assert capsule.source_video == {}
    assert capsule.product_context == {}
    assert capsule.visual_beats == ()
    assert capsule.assets == ()
```

- [x] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py::test_context_capsule_defaults_are_safe_empty_structures -q`

Expected: FAIL with `ModuleNotFoundError` or missing `ContextCapsule`.

- [x] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class ContextCapsule:
    task_intent: str
    source_video: Mapping[str, Any] = field(default_factory=dict)
    product_context: Mapping[str, Any] = field(default_factory=dict)
    visual_beats: tuple[Any, ...] = ()
    audio_constraints: Mapping[str, Any] = field(default_factory=dict)
    quality_bar: Mapping[str, Any] = field(default_factory=dict)
    assets: tuple[str, ...] = ()
    prior_outputs: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentStep:
    name: str
    reason: str
    required: bool = True


@dataclass(frozen=True)
class AgentPlan:
    task_intent: str
    steps: tuple[AgentStep, ...]
    risks: tuple[str, ...] = ()
```

- [x] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py::test_context_capsule_defaults_are_safe_empty_structures -q`

Expected: PASS.

## Task 2: Context-Based TaskRouter

**Files:**
- Create: `pixelle/pixelle_video/agents/router.py`
- Test: `pixelle/tests/test_agent_router.py`

**Interfaces:**
- Consumes: `ContextCapsule`
- Produces: `route_agents(context: ContextCapsule) -> AgentPlan`

- [x] **Step 1: Write the failing tests**

```python
from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.agents.router import route_agents


def _names(plan):
    return [step.name for step in plan.steps]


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
```

- [x] **Step 2: Run tests to verify they fail**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py -q`

Expected: FAIL with missing `route_agents`.

- [x] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from pixelle_video.agents.contracts import AgentPlan, AgentStep, ContextCapsule


def _step(name: str, reason: str) -> AgentStep:
    return AgentStep(name=name, reason=reason)


def route_agents(context: ContextCapsule) -> AgentPlan:
    risks: list[str] = []
    steps = [_step("ContextReader", "Build or verify the context capsule.")]

    if context.task_intent == "voiceover_existing_video":
        if not context.visual_beats:
            steps.append(_step("VideoBeatAgent", "Visual beats are missing and must be inferred before script alignment."))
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
        steps.extend(
            [
                _step("ListingReader", "Ground the brief in the listing."),
                _step("CreativeBriefAgent", "Create product-specific creative brief."),
                _step("VideoPlanAgent", "Author a data-only video plan."),
                _step("ComplianceJudge", "Check VN cosmetic claim safety."),
                _step("RenderAgent", "Render only from validated plan data."),
                _step("QAAgent", "Run post-render QA evidence."),
            ]
        )
    elif context.task_intent == "render_fix":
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

    return AgentPlan(task_intent=context.task_intent, steps=tuple(steps), risks=tuple(risks))
```

- [x] **Step 4: Run tests to verify they pass**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py -q`

Expected: PASS.

## Task 3: Issue Ownership and Patch Actions

**Files:**
- Modify: `pixelle/pixelle_video/agents/contracts.py`
- Modify: `pixelle/pixelle_video/agents/router.py`
- Test: `pixelle/tests/test_agent_router.py`

**Interfaces:**
- Produces: `AgentIssue(code: str, severity: str, message: str, line_id: str | None = None)`
- Produces: `IssueOwnership(code: str, fix_owner: str, safe_to_auto_run: bool, requires_semantic_retry: bool)`
- Produces: `PatchAction(issue: AgentIssue, fix_owner: str, action: str, safe_to_auto_run: bool, attempts: int)`
- Produces: `classify_issue_owner(issue: AgentIssue) -> IssueOwnership`
- Produces: `plan_patch_actions(issues: Sequence[AgentIssue], attempts_by_code: Mapping[str, int] | None = None, max_attempts: int = 2) -> tuple[PatchAction, ...]`

- [x] **Step 1: Write the failing tests**

```python
from pixelle_video.agents.contracts import AgentIssue
from pixelle_video.agents.router import classify_issue_owner, plan_patch_actions


def test_issue_ownership_routes_audio_silence_to_audio_composer():
    ownership = classify_issue_owner(
        AgentIssue("AUDIO_SILENCE_GAP", "error", "long silence")
    )

    assert ownership.fix_owner == "AudioComposerAgent"
    assert ownership.safe_to_auto_run is True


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
```

- [x] **Step 2: Run tests to verify they fail**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py -q`

Expected: FAIL with missing ownership symbols.

- [x] **Step 3: Write minimal implementation**

Add contracts:

```python
@dataclass(frozen=True)
class AgentIssue:
    code: str
    severity: str
    message: str
    line_id: str | None = None


@dataclass(frozen=True)
class IssueOwnership:
    code: str
    fix_owner: str
    safe_to_auto_run: bool
    requires_semantic_retry: bool


@dataclass(frozen=True)
class PatchAction:
    issue: AgentIssue
    fix_owner: str
    action: str
    safe_to_auto_run: bool
    attempts: int
```

Add router helpers:

```python
from typing import Mapping, Sequence

from pixelle_video.agents.contracts import AgentIssue, IssueOwnership, PatchAction


_OWNERS = {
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
    owner, safe, semantic = _OWNERS.get(issue.code, ("RootCauseAgent", False, True))
    return IssueOwnership(issue.code, owner, safe, semantic)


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
            actions.append(PatchAction(issue, "RootCauseAgent", "stop", False, attempts))
            continue
        action = "auto_patch" if ownership.safe_to_auto_run else "semantic_retry"
        actions.append(PatchAction(issue, ownership.fix_owner, action, ownership.safe_to_auto_run, attempts))
    return tuple(actions)
```

- [x] **Step 4: Run tests to verify they pass**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py -q`

Expected: PASS.

## Task 4: Targeted and Full Verification

**Files:**
- Verify changed tests and root gate.

**Interfaces:**
- Consumes: Phase 1/2 services plus Phase 3 contracts/router.
- Produces: command evidence for final report.

- [x] **Step 1: Run Phase 3 targeted tests**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_agent_router.py -q
```

Expected: all Phase 3 tests pass.

- [x] **Step 2: Run Phase 1 + Phase 2 + Phase 3 targeted tests**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_pronunciation.py pixelle\tests\test_vo_timeline.py pixelle\tests\test_audio_qa.py pixelle\tests\test_script_candidates.py pixelle\tests\test_agent_router.py -q
```

Expected: all targeted tests pass.

- [x] **Step 3: Run repository verification gate**

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
```

Expected: `VERIFY: GREEN`.

## Self-Review

- Spec coverage: Phase 3 covers TaskRouter context-based agent choice, issue ownership, safe deterministic patch actions, semantic retry routing, and repeated-failure stop behavior. Full export command remains Phase 5 by design.
- Placeholder scan: no placeholder work remains; each task includes exact files, interfaces, tests, commands, and expected outcomes.
- Type consistency: `ContextCapsule`, `AgentPlan`, `AgentIssue`, `IssueOwnership`, `PatchAction`, `route_agents`, `classify_issue_owner`, and `plan_patch_actions` are used consistently across tasks.
