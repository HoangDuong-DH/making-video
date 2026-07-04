# Adaptive Multi-Agent Video Export Phase 5 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a single adaptive export planning command path that builds context, routes agents, plans visual beats, scores script candidates, plans patch actions, and emits an evidence report.

**Architecture:** Phase 5 adds a pure pipeline module under `pixelle/pixelle_video/pipelines`. It composes Phase 1-4 primitives without running TTS/render by default; it reports whether the request is ready for deterministic render or which blockers/patch actions remain.

**Tech Stack:** Python 3, dataclasses, pytest, existing `ContextCapsule`, router, script candidate scoring, visual beat planner.

## Global Constraints

- Semantic layers emit data; deterministic layers render and verify that data.
- One command path must produce a report explaining agent choices and QA evidence.
- No final export can pass without schema-valid context, visual beats, selected candidate, and no blocking deterministic issues.
- Pronunciation fixes must remain data-driven.
- New behavior must be proven by tests that fail before implementation.
- Before completion, run targeted pytest and the root `verify.ps1` gate.

---

## File Structure

- Create `pixelle/pixelle_video/pipelines/adaptive_video_export.py`
  - Define request/report dataclasses.
  - Build context capsule.
  - Compose router, visual beat planning, candidate scoring, and patch planning.
- Create `pixelle/tests/test_adaptive_video_export.py`
  - Unit tests for end-to-end report planning, blockers, candidate selection, and patch actions.

## Task 1: Adaptive Export Report Path

**Files:**
- Create: `pixelle/pixelle_video/pipelines/adaptive_video_export.py`
- Test: `pixelle/tests/test_adaptive_video_export.py`

**Interfaces:**
- Produces: `AdaptiveExportRequest(...)`
- Produces: `AdaptiveExportReport(...)`
- Produces: `plan_adaptive_export(request: AdaptiveExportRequest) -> AdaptiveExportReport`

- [x] **Step 1: Write failing tests**
- [x] **Step 2: Run test to verify it fails**
- [x] **Step 3: Write minimal implementation**
- [x] **Step 4: Run test to verify it passes**

## Task 2: CLI-Friendly Report Serialization

**Files:**
- Modify: `pixelle/pixelle_video/pipelines/adaptive_video_export.py`
- Test: `pixelle/tests/test_adaptive_video_export.py`

**Interfaces:**
- Produces: `AdaptiveExportReport.to_dict() -> dict`
- Produces: `main(argv: Sequence[str] | None = None) -> int`

- [x] **Step 1: Write failing tests**
- [x] **Step 2: Run test to verify it fails**
- [x] **Step 3: Write minimal implementation**
- [x] **Step 4: Run test to verify it passes**

## Self-Review

- Spec coverage: covers one command path, context capsule, agent choices, candidate selection, patch action evidence, and readiness report.
- Placeholder scan: no placeholders remain.
- Type consistency: report fields are consumed by tests and remain data-only.
