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
- Modify: `pixelle/pixelle_video/indexing/products.py`
- Modify: `pixelle/pixelle_video/indexing/project_index.py`
- Modify: `pixelle/pixelle_video/indexing/validate.py`
- Modify: `PROJECT_INDEX.json`
- Test: `pixelle/tests/test_category_profiles.py`
- Test: `pixelle/tests/test_product_index.py`
- Test: `pixelle/tests/test_project_index.py`
- Test: `pixelle/tests/test_index_validate_cli.py`

**Interfaces:**
- Produces: `load_category_profiles(root: Path) -> dict[str, dict]`
- Produces: `get_category_profile(root: Path, profile_id: str) -> dict`
- Produces: `validate_category_profiles(root: Path, registry: Mapping[str, Any]) -> list[str]`
- Produces: product field `category_profile_id`
- Produces: project index field `category_profiles`
- Produces: `validate_products(root, products)` errors for missing or unknown `category_profile_id`

- [ ] **Step 1: Write failing tests**

```python
from pathlib import Path

import pytest

from pixelle_video.indexing.category_profiles import (
    get_category_profile,
    load_category_profiles,
    validate_category_profiles,
)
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


def test_category_profiles_validate_required_fields():
    registry = load_category_profiles(ROOT)

    errors = validate_category_profiles(ROOT, registry)

    assert errors == []
```

Append these tests to `pixelle/tests/test_product_index.py`:

```python
def test_product_registry_validation_requires_category_profile_id():
    products = load_products(ROOT)
    broken = dict(products)
    snail = dict(broken["snail_serum"])
    snail.pop("category_profile_id", None)
    broken["snail_serum"] = snail

    errors = validate_products(ROOT, broken)

    assert "product snail_serum missing category_profile_id" in errors


def test_product_registry_validation_rejects_unknown_category_profile_id():
    products = load_products(ROOT)
    broken = dict(products)
    snail = dict(broken["snail_serum"])
    snail["category_profile_id"] = "unknown_profile"
    broken["snail_serum"] = snail

    errors = validate_products(ROOT, broken)

    assert "product snail_serum category_profile_id unknown_profile not found" in errors
```

Append this assertion to `test_project_index_exposes_registry_paths` in `pixelle/tests/test_project_index.py`:

```python
assert index["category_profiles"] == "pixelle/data/category_profiles.json"
```

Keep the existing warning filter in `test_validate_all_returns_no_errors` in `pixelle/tests/test_index_validate_cli.py`, and add a targeted assertion that `validate_all(ROOT)` has no category-profile errors:

```python
errors = [error for error in validate_all(ROOT) if not error.startswith("warn:")]
assert not [error for error in errors if "category profile" in error.lower()]
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py pixelle\tests\test_product_index.py pixelle\tests\test_project_index.py pixelle\tests\test_index_validate_cli.py -q`

Expected: FAIL because `category_profiles.py`, `category_profile_id`, and the generated `category_profiles` index entry do not exist.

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

Update `pixelle/pixelle_video/indexing/products.py` so `validate_products(root, products)` loads `category_profiles.json`, requires every product to declare `category_profile_id`, and returns a validation error when the id is not present in the profile registry. Do not let an unknown profile fall through to a runtime `KeyError`.

Update `pixelle/pixelle_video/indexing/project_index.py` so `generate_project_index(root)` includes:

```python
"category_profiles": "pixelle/data/category_profiles.json",
```

and its path validator checks `category_profiles` with the same tracked-file semantics as `product_registry` and `asset_manifest`.

Update `pixelle/pixelle_video/indexing/validate.py` so `validate_all(root)` validates the category profile registry directly through `validate_category_profiles(root, load_category_profiles(root))` and still treats machine-local media warnings as non-fatal when tests filter `warn:`.

Regenerate `PROJECT_INDEX.json` through the existing generator command, not by hand:

```powershell
pixelle\.venv\Scripts\python -m pixelle_video.indexing.project_index
```

- [ ] **Step 4: Run GREEN**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py pixelle\tests\test_product_index.py pixelle\tests\test_project_index.py pixelle\tests\test_index_validate_cli.py -q`

Expected: PASS.

### Task 2: Context And Compliance Domain Plumbing

**Files:**
- Modify: `pixelle/tests/conftest.py`
- Modify: `pixelle/pixelle_video/orchestrator/context.py`
- Modify: `pixelle/pixelle_video/orchestrator/reporting.py`
- Modify: `pixelle/pixelle_video/orchestrator/run_product_video.py`
- Modify: `pixelle/tests/test_orchestrator_cli.py`
- Test: `pixelle/tests/test_orchestrator_context.py`
- Test: `pixelle/tests/test_orchestrator_cli.py`

**Interfaces:**
- Consumes: `get_category_profile(root, profile_id)`
- Produces: `capsule.product_context["category_profile"]`
- Produces: eval-store brief field `category_profile`
- Produces: human gate `CATEGORY_PROFILE_UNKNOWN` for missing/invalid profile

- [ ] **Step 1: Write failing tests**

First move the existing `cleanup_run_dir` fixture out of `pixelle/tests/test_orchestrator_cli.py` into `pixelle/tests/conftest.py` with the same callable interface:

```python
@pytest.fixture
def cleanup_run_dir():
    created: list[Path] = []

    def _cleanup(run_id: str, product_id: str = "snail_serum") -> None:
        run_dir = ROOT / "pixelle" / "runs" / product_id / run_id
        if run_dir.exists():
            shutil.rmtree(run_dir)
        created.append(run_dir)

    yield _cleanup

    for run_dir in created:
        if run_dir.exists():
            shutil.rmtree(run_dir)
```

Keep the existing `sys.path` setup in `conftest.py` and make the added fixture imports explicit:

```python
import pathlib
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

# make `import pixelle_video...` resolvable even without an editable install
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
```

Add this to `pixelle/tests/test_orchestrator_context.py`:

```python
def test_context_capsule_includes_category_profile():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    assert capsule.product_context["category_profile"]["id"] == "cosmetics_vn"
    assert capsule.product_context["category_profile"]["compliance_domain"] == "cosmetics_vn"
```

Add these to `pixelle/tests/test_orchestrator_cli.py`:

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

```python
def test_unknown_category_profile_becomes_human_gate(tmp_path, cleanup_run_dir, monkeypatch):
    cleanup_run_dir("unknown_category")

    original_builder = run_product_video_module.build_product_context_capsule

    def fake_builder(root, product_id):
        capsule = original_builder(root, product_id)
        product_context = dict(capsule.product_context)
        product_context["category_profile_id"] = "unknown_profile"
        product_context["category_profile_error"] = "unknown_profile"
        product_context.pop("category_profile", None)
        return replace(capsule, product_context=product_context)

    monkeypatch.setattr(
        run_product_video_module,
        "build_product_context_capsule",
        fake_builder,
    )

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="unknown_category",
        eval_store_path=tmp_path / "eval.jsonl",
        allow_render=True,
    )

    assert report["status"] == "blocked"
    assert any(gate["code"] == "CATEGORY_PROFILE_UNKNOWN" for gate in report["human_gates"])
    assert report["render"]["status"] == "blocked"
```

The test file must import `replace` and the module object used for monkeypatching:

```python
from dataclasses import replace

import pixelle_video.orchestrator.run_product_video as run_product_video_module
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: FAIL because `category_profile` is not in the capsule/seed and `CATEGORY_PROFILE_UNKNOWN` is not reported as a human gate.

- [ ] **Step 3: Implement plumbing**

Update `build_product_context_capsule` to resolve `category_profile_id` and place the profile in `product_context`. If the profile id is missing or unknown, catch the lookup error inside context building, set `category_profile_error`, and leave the run reportable.

Update reporting so `category_profile_error` creates:

```json
{
  "code": "CATEGORY_PROFILE_UNKNOWN",
  "severity": "blocking",
  "message": "Product category_profile_id is missing or unknown; verify product registry before render."
}
```

Update eval seed to include the full `category_profile` object when present plus compact `category_profile_id`.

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
- Produces: required concept fields `listing_read`, `core_tension`, `visual_world`, `proof_source`, `angle_name`, `angle_rationale`

- [ ] **Step 1: Write failing tests**

```python
from pathlib import Path

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.concept import build_concept_artifact
from pixelle_video.orchestrator.run_product_video import run_product_video

ROOT = Path(__file__).resolve().parents[2]


def test_concept_artifact_is_grounded_before_beats():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    assert concept["product_id"] == "snail_serum"
    assert concept["category_profile_id"] == "cosmetics_vn"
    assert concept["listing_read"]
    assert concept["core_tension"]
    assert concept["visual_world"]
    assert concept["proof_source"]
    assert concept["angle_name"]
    assert concept["angle_rationale"]
    assert concept["anti_template_checks"]["no_prior_project_as_standard"] is True
```

```python
def test_concept_artifact_is_product_grounded_not_category_template():
    serum_capsule = build_product_context_capsule(ROOT, "snail_serum")
    toy_capsule = ContextCapsule(
        task_intent="product_video_from_listing",
        product_context={
            "id": "baby_texture_book",
            "display_name": "Sách vải kích thích thị giác zig zag",
            "category": "baby_toys",
            "market": "VN",
            "brand": "Demo Baby",
            "category_profile_id": "baby_toys",
            "category_profile": {
                "id": "baby_toys",
                "compliance_domain": "baby_toys",
                "concept_requirements": ["age_range", "safety_evidence", "parent_benefit"],
            },
            "listing_text": "Sách vải kích thích thị giác zig zag cho trẻ sơ sinh, nhiều mảng tương phản đen trắng.",
            "listing_visual_identity": {
                "palette": ["black", "white", "primary accents"],
                "tone": "playful visual stimulation",
            },
            "asset_gap": {"missing_required_asset_ids": []},
        },
        quality_bar={
            "video_read": "Sách vải kích thích thị giác zig zag cho baby_toys VN, tông black/white/primary accents.",
            "shot_variance": 6,
            "motion_energy": 5,
            "visual_density": 4,
        },
    )

    serum_concept = build_concept_artifact(serum_capsule)
    toy_concept = build_concept_artifact(toy_capsule)

    assert "Serum Ốc Sên Beauty Visage" in serum_concept["listing_read"]
    assert "zig zag" in toy_concept["listing_read"]
    assert "Serum Ốc Sên Beauty Visage" in serum_concept["angle_rationale"]
    assert "zig zag" in toy_concept["angle_rationale"]
    assert (serum_concept["angle_name"], serum_concept["angle_rationale"]) != (
        toy_concept["angle_name"],
        toy_concept["angle_rationale"],
    )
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

```python
def test_concept_gate_failure_blocks_render(tmp_path, cleanup_run_dir, monkeypatch):
    cleanup_run_dir("concept_gate_failed")

    def failing_concept(capsule):
        return {
            "product_id": capsule.product_context["id"],
            "category_profile_id": capsule.product_context["category_profile_id"],
            "listing_read": "",
            "core_tension": "",
            "visual_world": "",
            "proof_source": "",
            "angle_name": "",
            "angle_rationale": "",
            "anti_template_checks": {
                "no_prior_project_as_standard": True,
                "product_grounded": False,
            },
            "taste_gate": {
                "status": "failed",
                "findings": ["listing_read is empty", "concept is not product-grounded"],
            },
        }

    monkeypatch.setattr(run_product_video_module, "build_concept_artifact", failing_concept)

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="concept_gate_failed",
        eval_store_path=tmp_path / "eval.jsonl",
        allow_render=True,
    )

    assert report["status"] == "blocked"
    assert any(gate["code"] == "CONCEPT_GATE_FAILED" for gate in report["human_gates"])
    assert report["render"]["status"] == "blocked"
```

The test file must also import the module object for monkeypatching:

```python
import pixelle_video.orchestrator.run_product_video as run_product_video_module
```

- [ ] **Step 2: Run RED**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: FAIL because concept module/artifact does not exist and `CONCEPT_GATE_FAILED` is not wired.

- [ ] **Step 3: Implement deterministic concept builder**

The first implementation derives concept fields from listing text, category profile, visual identity, and asset gap. It must not generate beats. It should produce `taste_gate.status="pending"` when semantic taste is unavailable and deterministic checks pass.

This deterministic builder is only the structure carrier and gate input for Phase D. The creative authoring step still belongs to the later LLM author, with `video-taste` as the semantic gate. Do not treat the deterministic concept builder as the final creative angle generator, and do not let profile-level defaults make every `cosmetics_vn` product share one `angle_name` plus `angle_rationale`.

The deterministic checks fail when any required field is empty, when `listing_read` lacks product-specific listing content, when `angle_rationale` does not cite product-specific listing content, or when anti-template checks are false. Reporting converts those findings into:

```json
{
  "code": "CONCEPT_GATE_FAILED",
  "severity": "blocking",
  "message": "Concept gate failed; fix product-grounded concept before render."
}
```

- [ ] **Step 4: Run GREEN**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: PASS.

### Task 4: Verification

**Files:**
- No production files unless tests reveal a concrete issue.

- [ ] **Step 1: Run focused tests**

Run: `pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_category_profiles.py pixelle\tests\test_product_index.py pixelle\tests\test_project_index.py pixelle\tests\test_index_validate_cli.py pixelle\tests\test_orchestrator_concept.py pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_cli.py -q`

Expected: PASS.

- [ ] **Step 2: Run validator**

Run: `pixelle\.venv\Scripts\python -m pixelle_video.indexing.validate`

Expected: `INDEX VALIDATION: OK`.

- [ ] **Step 3: Run full gate**

Run: `powershell -ExecutionPolicy Bypass -File .\verify.ps1`

Expected: `VERIFY: GREEN`.

## Self-Review

- Spec coverage: D0 category profile, compliance domain, concept-before-beats, profile BGM, paid asset gate awareness, and no prior-project-as-standard are covered.
- Review coverage: P1 is covered by product validation and profile lookup tests; P2 is covered by `CATEGORY_PROFILE_UNKNOWN` and `CONCEPT_GATE_FAILED` RED tests; P3 is covered by explicit `core_tension`, `visual_world`, and `proof_source` assertions; P4 is covered by product-grounded concept tests plus the deterministic-builder framing; P5 is covered by project index generation and validation updates. The fixture nit is covered by moving `cleanup_run_dir` to `conftest.py`.
- Completion scan: no unfinished tokens remain.
- Type consistency: category profile APIs and concept artifact fields are named consistently across tasks.
