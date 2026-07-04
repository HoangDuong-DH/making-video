# E2E Orchestrator Phase C Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the guarded render branch for product-video orchestration while preserving blocked-run as a valid end state.

**Architecture:** Phase C keeps Phase B's product context, routing, gate reporting, and eval-store seed. It adds a small injectable render runner that calls the existing `editor.finalize` only when the user requested render and all blocking human gates are clear. Attempts are capped at two and every stopped or retried attempt records a concrete finding.

**Tech Stack:** Python 3.13, pytest, existing `pixelle_video.agents.editor.finalize`, existing `ContextCapsule` and `AgentPlan`, JSON artifacts under `pixelle/runs/<product_id>/<run_id>/`.

## Global Constraints

- Do not replace NativeReel or `editor.finalize`.
- Do not run LLM route selection at runtime.
- Semantic or vision patching is disabled by default and may only run with explicit `--allow-llm`.
- Pending human gates are a valid end state and must not be treated as failure.
- Render attempts are capped at two.
- Every retry or stop must cite a concrete finding code.
- `snail_serum` remains blocked until missing native footage and listing verification are resolved.
- `verify.ps1` must stay cheap beyond the existing smoke render.

---

### Task 1: Guarded Render Runner

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/render_runner.py`
- Test: `pixelle/tests/test_orchestrator_render_runner.py`

**Interfaces:**
- Consumes: `ContextCapsule`, `render_allowed(capsule, human_gates)`, and an injectable `editor_finalize(data, out_path, public_dir, allow_llm_pass)`.
- Produces: `run_render_attempts(capsule, output_path, human_gates, allow_render=False, allow_llm=False, editor_finalize=None, max_attempts=2) -> tuple[str, list[dict]]`.

- [ ] **Step 1: Write failing tests**

```python
def test_render_runner_skips_when_user_did_not_request_render(tmp_path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=False,
        editor_finalize=_fail_if_called,
    )
    assert status == "ready_to_render"
    assert attempts == [
        {
            "attempt": 0,
            "status": "skipped",
            "finding_code": "RENDER_NOT_REQUESTED",
            "fix_owner": "HumanGate",
            "action": "stop",
            "deterministic": True,
        }
    ]
```

```python
def test_render_runner_calls_editor_when_gate_passes(tmp_path):
    calls = []
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule({"video_plan": {"beats": []}}),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=lambda data, **kw: calls.append((data, kw)) or {"accepted": True, "video_segment_path": str(tmp_path / "out.mp4")},
    )
    assert status == "rendered"
    assert calls
    assert attempts[0]["finding_code"] == "EDITOR_FINALIZE_ACCEPTED"
```

```python
def test_render_runner_caps_failed_attempts_at_two(tmp_path):
    status, attempts = run_render_attempts(
        capsule=_renderable_capsule(),
        output_path=tmp_path / "out.mp4",
        human_gates=[],
        allow_render=True,
        editor_finalize=lambda data, **kw: {"accepted": False, "error": "audio failed"},
        max_attempts=2,
    )
    assert status == "render_blocked"
    assert len([a for a in attempts if a["status"] == "failed"]) == 2
    assert attempts[-1]["finding_code"] == "MAX_RENDER_ATTEMPTS_REACHED"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_render_runner.py -q`

Expected: FAIL because `pixelle_video.orchestrator.render_runner` does not exist.

- [ ] **Step 3: Implement minimal render runner**

Implement `run_render_attempts` with these rules:
- If `render_allowed` is false, return `("blocked", [MISSING_RENDER_GATE])`.
- If `allow_render` is false, return `("ready_to_render", [RENDER_NOT_REQUESTED])`.
- Otherwise call `editor.finalize` through the injectable.
- If accepted, return `("rendered", [EDITOR_FINALIZE_ACCEPTED])`.
- If not accepted, repeat until `max_attempts`.
- After cap, append `MAX_RENDER_ATTEMPTS_REACHED`.

- [ ] **Step 4: Run test to verify it passes**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_render_runner.py -q`

Expected: PASS.

### Task 2: Orchestrator Wiring

**Files:**
- Modify: `pixelle/pixelle_video/orchestrator/run_product_video.py`
- Modify: `pixelle/pixelle_video/orchestrator/reporting.py`
- Test: `pixelle/tests/test_orchestrator_cli.py`

**Interfaces:**
- Consumes: `run_render_attempts(...)`.
- Produces: `run_product_video(..., allow_render: bool, allow_llm: bool = False, editor_finalize=None) -> dict`.

- [ ] **Step 1: Write failing integration tests**

```python
def test_run_product_video_does_not_render_snail_when_blocked(tmp_path, cleanup_run_dir):
    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="blocked_render_request",
        allow_render=True,
        eval_store_path=tmp_path / "eval_store.jsonl",
        editor_finalize=_fail_if_called,
    )
    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report["attempts"][0]["finding_code"] == "MISSING_RENDER_GATE"
```

```python
def test_run_product_video_records_ready_attempt_when_render_not_requested(tmp_path, cleanup_run_dir, monkeypatch):
    monkeypatch.setattr(
        "pixelle_video.orchestrator.run_product_video.human_gates_from_capsule",
        lambda capsule: [{"code": "ADAS_HUMAN_RATING_PENDING", "status": "pending"}],
    )
    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="ready_no_render",
        allow_render=False,
        eval_store_path=tmp_path / "eval_store.jsonl",
    )
    assert report["status"] == "ready_to_render"
    assert report["attempts"][0]["finding_code"] == "RENDER_NOT_REQUESTED"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_cli.py pixelle\tests\test_orchestrator_report.py -q`

Expected: FAIL because `run_product_video` does not accept `editor_finalize` or write render attempts into the report.

- [ ] **Step 3: Wire render runner**

Update `run_product_video` to:
- accept `allow_llm=False` and `editor_finalize=None`
- call `run_render_attempts`
- write `report["status"]` from the render runner result
- write `report["attempts"]`
- keep `render_allowed` based on gate state

- [ ] **Step 4: Add CLI flag**

Add `--allow-llm` to `run_product_video.py`, default off, and pass it into `run_product_video`.

- [ ] **Step 5: Run tests to verify they pass**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_render_runner.py pixelle\tests\test_orchestrator_cli.py pixelle\tests\test_orchestrator_report.py -q`

Expected: PASS.

### Task 3: Verification

**Files:**
- No production files unless tests reveal a concrete issue.

**Interfaces:**
- Consumes: all Phase C changes.
- Produces: verification evidence.

- [ ] **Step 1: Run focused suite**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_render_runner.py pixelle\tests\test_orchestrator_cli.py pixelle\tests\test_orchestrator_report.py pixelle\tests\test_orchestrator_validate.py -q`

Expected: PASS.

- [ ] **Step 2: Run validator**

Run from repo root: `pixelle\.venv\Scripts\python -m pixelle_video.indexing.validate`

Expected: `INDEX VALIDATION: OK`.

- [ ] **Step 3: Run full gate**

Run: `powershell -ExecutionPolicy Bypass -File .\verify.ps1`

Expected: `VERIFY: GREEN`.

## Self-Review

- Spec coverage: Phase C render branch, blocked-run semantics, max two attempts, concrete finding log, zero-token default, and existing `editor.finalize` reuse are covered.
- Placeholder scan: no TBD/TODO/fill-in placeholders remain.
- Type consistency: `run_render_attempts` returns `(status: str, attempts: list[dict])`; `run_product_video` stores those values directly into `report`.
