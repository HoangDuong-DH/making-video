# Product Authoring D0-D1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add category-profile compliance routing and a concept/angle gate so Product Authoring can create product-specific video data without cloning prior project law, structure, music, or style.

**Architecture:** D0 introduces a data-driven `category_profiles` registry and wires product context to a compliance domain. D1 adds a concept artifact that must be produced and taste-checked before any `native_data` beats are authored. The work stays zero-token by default; semantic taste remains opt-in through `--allow-llm`.

**Tech Stack:** Python 3.13, pytest, JSON registries under `pixelle/data`, existing orchestrator context/report artifacts, existing compliance/taste services.

## Global Constraints

- No hardcoded category rules in authoring code.
- Unknown category profiles fail closed with a human gate.
- Do not reuse previous projects as target style standards.
- Concept/angle is required before beat generation.
- Runtime LLM use remains off by default.
- Paid i2v requires explicit human approval before execution.
- Eval-store remains append-only.
- `verify.ps1` must remain green.

---

### Task 1: Category Profile Registry

**Files:**
- Create: `pixelle/pixelle_video/indexing/category_profiles.py`
- Create: `pixelle/data/category_profiles.json`
- Modify: `pixelle/data/products.index.json`
- Test: `pixelle/tests/test_category_profiles.py`

**Interfaces:**
- Produces: `load_category_profiles(root: Path) -> dict[str, dict]`
- Produces: `get_category_profile(root: Path, profile_id: str) -> dict`
- Produces: product field `category_profile_id`

- [ ] **Step 1: Write failing tests**

```python
from pathlib import Path

import pytest

from pixelle_video.indexing.category_profiles import get_category_profile
from pixelle_video.indexing.products import get_product

ROOT = Path(__file__).resolve().parents[2]


def test_snail_serum_declares_cosmetics_profile():
    product = get_product(ROOT, "snail_serum")
    assert product["category_profile_id"] == "cosmetics_vn"
    profile = get_category_profile(ROOT, product["category_profile_id"])
    assert profile["compliance_domain"] == "cosmetics_vn"
    assert "bgm_registry" in profile


def test_baby_toys_profile_exists_and_is_not_cosmetics():
    profile = get_category_profile(ROOT, "baby_toys")
    assert profile["compliance_domain"] == "baby_toys"
    assert profile["compliance_domain"] != "cosmetics_vn"


def test_unknown_category_profile_fails_closed():
    with pytest.raises(KeyError):
        get_category_profile(ROOT, "unknown_profile")
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py -q`

Expected: FAIL because `category_profiles.py` does not exist.

- [ ] **Step 3: Implement registry**

Create `pixelle/data/category_profiles.json`:

```json
{
  "schema_version": 1,
  "profiles": {
    "cosmetics_vn": {
      "id": "cosmetics_vn",
      "market": "VN",
      "compliance_domain": "cosmetics_vn",
      "claim_posture": "soft cosmetic support claims only",
      "required_human_gates": ["listing_verification"],
      "bgm_registry": ["skincare_soft_trust", "night_luxe_serum"],
      "asset_generation_policy": {
        "paid_i2v_allowed": true,
        "requires_approval": true
      },
      "concept_requirements": ["listing_read", "core_tension", "proof_source"]
    },
    "baby_toys": {
      "id": "baby_toys",
      "market": "VN",
      "compliance_domain": "baby_toys",
      "claim_posture": "child-safe product claims require explicit evidence",
      "required_human_gates": ["listing_verification", "safety_claim_verification"],
      "bgm_registry": ["gentle_playful", "warm_family"],
      "asset_generation_policy": {
        "paid_i2v_allowed": true,
        "requires_approval": true
      },
      "concept_requirements": ["age_range", "safety_evidence", "parent_benefit"]
    }
  }
}
```

Add `"category_profile_id": "cosmetics_vn"` to `snail_serum` in `products.index.json`.

- [ ] **Step 4: Run GREEN**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py -q`

Expected: PASS.

### Task 2: Context And Compliance Domain Plumbing

**Files:**
- Modify: `pixelle/pixelle_video/orchestrator/context.py`
- Modify: `pixelle/pixelle_video/orchestrator/reporting.py`
- Modify: `pixelle/pixelle_video/orchestrator/run_product_video.py`
- Test: `pixelle/tests/test_orchestrator_context.py`
- Test: `pixelle/tests/test_orchestrator_cli.py`

**Interfaces:**
- Consumes: `get_category_profile(root, profile_id)`
- Produces: `capsule.product_context["category_profile"]`
- Produces: eval-store brief field `category_profile`
- Produces: human gate `CATEGORY_PROFILE_UNKNOWN` for missing/invalid profile

- [ ] **Step 1: Write failing tests**

```python
def test_context_capsule_includes_category_profile():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    assert capsule.product_context["category_profile"]["id"] == "cosmetics_vn"
    assert capsule.product_context["category_profile"]["compliance_domain"] == "cosmetics_vn"
```

```python
def test_eval_seed_contains_full_category_profile(tmp_path, cleanup_run_dir):
    cleanup_run_dir("category_seed")
    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="category_seed",
        eval_store_path=tmp_path / "eval.jsonl",
    )
    assert report["eval_store_seed"]["brief"]["category_profile"]["id"] == "cosmetics_vn"
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: FAIL because `category_profile` is not in the capsule/seed.

- [ ] **Step 3: Implement plumbing**

Update `build_product_context_capsule` to resolve `category_profile_id` and place the profile in `product_context`. Update eval seed to include the full `category_profile` object plus compact `category_profile_id`.

- [ ] **Step 4: Run GREEN**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: PASS.

### Task 3: Concept Artifact Gate

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/concept.py`
- Modify: `pixelle/pixelle_video/orchestrator/run_product_video.py`
- Test: `pixelle/tests/test_orchestrator_concept.py`
- Test: `pixelle/tests/test_orchestrator_cli.py`

**Interfaces:**
- Produces: `build_concept_artifact(capsule: ContextCapsule) -> dict`
- Produces: run artifact `concept.json`
- Produces: report field `concept`
- Produces: human gate `CONCEPT_GATE_FAILED` when deterministic concept checks fail

- [ ] **Step 1: Write failing tests**

```python
from pathlib import Path

from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.concept import build_concept_artifact

ROOT = Path(__file__).resolve().parents[2]


def test_concept_artifact_is_grounded_before_beats():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    assert concept["product_id"] == "snail_serum"
    assert concept["category_profile_id"] == "cosmetics_vn"
    assert concept["listing_read"]
    assert concept["angle_name"]
    assert concept["angle_rationale"]
    assert concept["anti_template_checks"]["no_prior_project_as_standard"] is True
```

```python
def test_orchestrator_writes_concept_artifact(tmp_path, cleanup_run_dir):
    cleanup_run_dir("concept_run")
    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="concept_run",
        eval_store_path=tmp_path / "eval.jsonl",
    )
    concept_path = Path(report["paths"]["run_dir"]) / "concept.json"
    assert concept_path.exists()
    assert report["concept"]["taste_gate"]["status"] in {"passed", "pending"}
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: FAIL because concept module/artifact does not exist.

- [ ] **Step 3: Implement deterministic concept builder**

The first implementation derives concept fields from listing text, category profile, visual identity, and asset gap. It must not generate beats. It should produce `taste_gate.status="pending"` when semantic taste is unavailable and deterministic checks pass.

- [ ] **Step 4: Run GREEN**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: PASS.

### Task 4: Verification

**Files:**
- No production files unless tests reveal a concrete issue.

- [ ] **Step 1: Run focused tests**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: PASS.

- [ ] **Step 2: Run validator**

Run: `pixelle\.venv\Scripts\python -m pixelle_video.indexing.validate`

Expected: `INDEX VALIDATION: OK`.

- [ ] **Step 3: Run full gate**

Run: `powershell -ExecutionPolicy Bypass -File .\verify.ps1`

Expected: `VERIFY: GREEN`.

## Self-Review

- Spec coverage: D0 category profile, compliance domain, concept-before-beats, profile BGM, paid asset gate awareness, and no prior-project-as-standard are covered.
- Completion scan: no unfinished tokens remain.
- Type consistency: category profile APIs and concept artifact fields are named consistently across tasks.
