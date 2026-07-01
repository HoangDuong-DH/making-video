# Design — Superpowers Discipline + MAS Harness (2026-07-01)

> Grounded in the real superpowers repo (skills/*). Follows the brainstorming HARD GATE:
> **no implementation code until this design is approved.**

## Goal
Stop quality from depending on the user catching errors. Two phases, sequential:
1. **Discipline foundation** — a real regression net (tests) + the superpowers gates (TDD, verification-before-completion, subagent review) around the DETERMINISTIC core.
2. **MAS harness** — turn the pipeline into a Workflow-orchestrated multi-agent system over engines-as-tools.

## Non-goals (now)
- NOT rewriting the render engine (`NativeReel.tsx`) or re-rendering finished videos.
- NOT unit-testing render/vision I/O (Remotion, Claude calls) — those get a smoke/contract test, not unit tests.
- NOT touching compliance semantics (only lock them in with tests).

## Context (verified)
The deterministic, pure-logic core has **ZERO tests** — this is the root cause of recurring regressions (fix A silently breaks B). Testable units:
- `pixelle_video/services/compliance.py` — VN-ad forbidden-term gate (fail-CLOSED, legal-critical)
- `pixelle_video/agents/editor_edits.py` — `apply_edits` whitelist + **beat-type guard** (added this session with no tests) + clamps + compliance auto-revert
- `pixelle_video/services/auto_patch.py` — `apply_render_fixes` (findings → dict patches)
- `pixelle_video/pipelines/brief_to_native.py` — `normalize_native_data` (str→list headline, marker strip, fillBlend coercion)
- `pixelle_video/services/qa.py` — `check_render_rules` (findings + hard_count)
- `pixelle_video/paths.py` — sibling resolution + env override
The Editor Agent exists; there is NO orchestrator/specialist roster and the Workflow harness is unused.

## Phase 1 — Discipline foundation
**Deliverables**
1. `pixelle/tests/` pytest suite covering the 6 units above (characterization tests for current behavior + TDD for any new change). Each test uses REAL code (no mocks unless unavoidable — TDD anti-patterns doc).
2. `verify.ps1` at studio root = the **"done" gate**: runs `pytest` + a frame-0 smoke render (assert exit 0 + file exists) + `qa` self-test. Nothing is "done" until `verify.ps1` is green (verification-before-completion iron law).
3. Wire the gate into README/START_HERE.

**Process (superpowers)**
- **Harness (max):** dispatch **parallel test-writer subagents — one per module** (dispatching-parallel-agents; independent, no shared state), each: read module → write characterization tests → run → report RED/GREEN with evidence. Model: standard tier.
- Then a **reviewer subagent** (requesting-code-review) checks each test file for anti-patterns (mocks, test-only methods, coupling) before it counts.
- I (controller) keep context, integrate, run `verify.ps1`, report with evidence.

**Definition of done (Phase 1):** `verify.ps1` green; every listed unit has tests that fail when the logic is reverted (red-green proven); reviewer subagent approved.

## Phase 2 — MAS harness (only after Phase 1 green)
Workflow-orchestrated roster over engines-as-tools (deterministic-first, structured JSON handoffs):
```
orchestrator(script)
  → strategist (brief → angle/insight)
  → copywriter (VN copy)  →→ compliance.py lint (fail-closed, auto-revert)
  → art-director (theme + asset manifest plan)
  → editor (brief_to_native → NativeReel data dict)
  → voice (VO spec → vieneu)
  → RENDER (NativeReel) → QA (qa.py + full-res critic, ADVERSARIAL panel verify)
  → finishing (speed) → finishing-a-development-branch
```
Each stage = a schema-constrained subagent; QA uses a diverse-lens verify panel (not single critic). Agents only where judgment is needed; everything mechanical stays deterministic code.

## Risks
- Characterization tests may lock in a CURRENT bug as "expected" → mitigate: reviewer subagent flags suspicious assertions; I eyeball compliance cases.
- Smoke render needs node/ffmpeg + a built venv → `verify.ps1` degrades gracefully (skips render if toolchain absent, still runs pytest).

## APPROVAL GATE
Approve → I invoke `writing-plans` (bite-size tasks, exact files, TDD steps) → execute via subagent-driven development → subagent review → `verify.ps1`. Nothing is coded before approval.
