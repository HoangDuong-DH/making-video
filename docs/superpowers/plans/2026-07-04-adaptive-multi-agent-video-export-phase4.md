# Adaptive Multi-Agent Video Export Phase 4 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add deterministic visual-beat extraction foundations: sample timing, OCR-ready beat metadata, frame extraction command recipes, and contact-sheet command recipes.

**Architecture:** Phase 4 adds a pure planning service under `pixelle/pixelle_video/services`. It does not run ffmpeg or OCR in unit tests; it creates deterministic metadata and command recipes that VideoBeatAgent or a runner can execute later.

**Tech Stack:** Python 3, dataclasses, pathlib, pytest, existing `VisualBeat` contract shape.

## Global Constraints

- Keep creative interpretation out of code; code may contain deterministic floors and primitives only.
- Visual beat extraction must emit data with confidence and provenance metadata.
- OCR/scene summaries may be noisy; this phase must allow manual or later semantic overrides.
- Commands are recipes, not hidden side effects in the planner.
- New behavior must be proven by tests that fail before implementation.
- Before completion, run targeted pytest and the root `verify.ps1` gate.

---

## File Structure

- Create `pixelle/pixelle_video/services/visual_beats.py`
  - Define frame sample and visual beat metadata dataclasses.
  - Compute deterministic sample times and beat ranges.
  - Build ffmpeg frame extraction and contact-sheet command recipes.
- Create `pixelle/tests/test_visual_beats.py`
  - Unit tests for sample timing, beat ranges, command recipes, and provenance.

## Task 1: Sample Times and Beat Metadata

**Files:**
- Create: `pixelle/pixelle_video/services/visual_beats.py`
- Test: `pixelle/tests/test_visual_beats.py`

**Interfaces:**
- Produces: `FrameSample(index: int, time_ms: int, path: str, provenance: str = "generated")`
- Produces: `VisualBeatCandidate(id: str, start_ms: int, end_ms: int, scene: str, frame_time_ms: int, frame_path: str, onscreen_text: tuple[str, ...] = (), confidence: float = 0.5, provenance: str = "generated")`
- Produces: `compute_sample_times(duration_ms: int, max_samples: int = 6) -> tuple[int, ...]`
- Produces: `beats_from_samples(samples, duration_ms, scene_prefix="visual beat") -> tuple[VisualBeatCandidate, ...]`

- [x] **Step 1: Write failing tests**
- [x] **Step 2: Run test to verify it fails**
- [x] **Step 3: Write minimal implementation**
- [x] **Step 4: Run test to verify it passes**

## Task 2: Command Recipes

**Files:**
- Modify: `pixelle/pixelle_video/services/visual_beats.py`
- Test: `pixelle/tests/test_visual_beats.py`

**Interfaces:**
- Produces: `build_frame_extract_commands(video_path, sample_times_ms, out_dir, width=820, prefix="vb") -> tuple[tuple[str, ...], ...]`
- Produces: `build_contact_sheet_command(frame_paths, out_path, cols=3, tile_width=360, tile_height=640) -> tuple[str, ...]`

- [x] **Step 1: Write failing tests**
- [x] **Step 2: Run test to verify it fails**
- [x] **Step 3: Write minimal implementation**
- [x] **Step 4: Run test to verify it passes**

## Self-Review

- Spec coverage: covers frame sampling, contact-sheet recipes, OCR-ready metadata, confidence, and provenance.
- Placeholder scan: no placeholders remain.
- Type consistency: interfaces match tests and later Phase 5 usage.
