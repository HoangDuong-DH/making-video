# E2E Orchestrator Phase A Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Phase A0/A foundation for the E2E orchestrator: reconcile existing WIP status, generate a project index, add a canonical product registry, add an asset manifest plus asset-gap report, and wire cheap validation into `verify.ps1`.

**Architecture:** Reuse the existing adaptive export contracts instead of adding a second agent system. Add a small `pixelle_video.indexing` package with pure-Python validators and generators. Commit generated/index data as explicit repo artifacts, but make tests regenerate and compare them so they do not become hand-written truth.

**Tech Stack:** Python 3 standard library, dataclasses/typing/pathlib/json, existing pytest suite, PowerShell `verify.ps1`.

## Global Constraints

- Build on `pixelle/pixelle_video/agents/contracts.py`, `pixelle/pixelle_video/agents/router.py`, and `pixelle/pixelle_video/pipelines/adaptive_video_export.py`; do not create parallel context or router formats.
- Product ids are canonical ASCII; the first required id is `snail_serum`.
- Product display names may contain Vietnamese text; `snail_serum.display_name` is `Serum Ốc Sên Beauty Visage`.
- `products.index.json` must include `listing_visual_identity` with palette, tone, typography notes, and reference image order.
- `PROJECT_INDEX.json` is generated from existing repo files and validated by tests; it is not a manually maintained source of truth.
- `assets.manifest.json` must support an asset-gap report before render.
- `verify.ps1` gets cheap checks only: project index validation, product index validation, asset manifest validation, and dry-run-friendly indexing checks. It must not add a second full render.
- Semantic or vision patching remains off by default in the future orchestrator; Phase A must not add token-using runtime behavior.
- The eval-store is append-only; Phase A docs must not describe update-in-place rating behavior.

---

## File Structure

- Modify `docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md` to mark the existing work as a planner/report layer and point runtime orchestration to the new E2E spec.
- Modify `docs/superpowers/INDEX.md` to reflect the new status.
- Create `PROJECT_INDEX.json` as generated project summary.
- Create `pixelle/data/products.index.json` with `snail_serum`.
- Create `pixelle/data/assets.manifest.json` with initial snail-serum asset inventory and known gaps.
- Create `pixelle/pixelle_video/indexing/__init__.py`.
- Create `pixelle/pixelle_video/indexing/project_index.py`.
- Create `pixelle/pixelle_video/indexing/products.py`.
- Create `pixelle/pixelle_video/indexing/assets.py`.
- Create `pixelle/pixelle_video/indexing/validate.py`.
- Create `pixelle/tests/test_e2e_docs_status.py`.
- Create `pixelle/tests/test_project_index.py`.
- Create `pixelle/tests/test_product_index.py`.
- Create `pixelle/tests/test_asset_manifest.py`.
- Modify `verify.ps1` to run the new validator after pytest and before QA self-test.

---

### Task 1: Reconcile Existing WIP Status

**Files:**
- Modify: `docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md`
- Modify: `docs/superpowers/INDEX.md`
- Create: `pixelle/tests/test_e2e_docs_status.py`

**Interfaces:**
- Produces: docs that state the 2026-07-04 adaptive export work is implemented as a planner/report layer, while runtime orchestration belongs to `2026-07-04-e2e-orchestrator-foundation-design.md`.
- Consumes: no code from later tasks.

- [ ] **Step 1: Write the failing docs-status test**

Create `pixelle/tests/test_e2e_docs_status.py`:

```python
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_adaptive_export_spec_is_marked_as_planner_wip():
    text = (ROOT / "docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md").read_text(encoding="utf-8")

    assert "implemented as a planner/report layer" in text
    assert "runtime orchestration" in text
    assert "2026-07-04-e2e-orchestrator-foundation-design.md" in text


def test_superpowers_index_lists_e2e_foundation_spec():
    text = (ROOT / "docs/superpowers/INDEX.md").read_text(encoding="utf-8")

    assert "2026-07-04-e2e-orchestrator-foundation-design.md" in text
    assert "SPEC REVIEW FIXES APPLIED" in text
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_e2e_docs_status.py -q
```

Expected: FAIL because the old adaptive-export spec does not yet contain the reconciliation text.

- [ ] **Step 3: Update the old adaptive export spec**

At the top of `docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md`, replace the stale status block with:

```markdown
Status: implemented as a planner/report layer through Phase 1-5 on 2026-07-04.
Runtime orchestration is intentionally not implemented here. The runtime E2E
orchestrator is specified in
`2026-07-04-e2e-orchestrator-foundation-design.md` and must build on the
contracts in this document instead of creating parallel context/router formats.
```

Update `docs/superpowers/INDEX.md` so the row for `2026-07-04-adaptive-multi-agent-video-export-design.md` says:

```markdown
| `specs/2026-07-04-adaptive-multi-agent-video-export-design.md` | Adaptive export contracts/planner: ContextCapsule, router, script scoring, visual beat planning, patch action report | **PLANNER DONE**; runtime orchestration moved to `2026-07-04-e2e-orchestrator-foundation-design.md` |
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_e2e_docs_status.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md docs/superpowers/INDEX.md pixelle/tests/test_e2e_docs_status.py
git commit -m "docs: reconcile adaptive export and e2e specs"
```

---

### Task 2: Generated Project Index

**Files:**
- Create: `pixelle/pixelle_video/indexing/__init__.py`
- Create: `pixelle/pixelle_video/indexing/project_index.py`
- Create: `PROJECT_INDEX.json`
- Create: `pixelle/tests/test_project_index.py`

**Interfaces:**
- Produces:
  - `generate_project_index(root: Path) -> dict`
  - `validate_project_index(root: Path, index: Mapping[str, Any]) -> list[str]`
  - `load_project_index(root: Path) -> dict`
- Consumes: root docs and existing repo paths.

- [ ] **Step 1: Write the failing project-index tests**

Create `pixelle/tests/test_project_index.py`:

```python
import json
from pathlib import Path

from pixelle_video.indexing.project_index import (
    generate_project_index,
    load_project_index,
    validate_project_index,
)


ROOT = Path(__file__).resolve().parents[2]


def test_project_index_matches_generated_output():
    generated = generate_project_index(ROOT)
    committed = json.loads((ROOT / "PROJECT_INDEX.json").read_text(encoding="utf-8"))

    assert committed == generated


def test_project_index_has_required_sections():
    index = load_project_index(ROOT)

    assert index["schema_version"] == 1
    assert index["canonical_branch"] == "phase1-test-net"
    assert "START_HERE.md" in index["onboarding_docs"]
    assert "docs/superpowers/INDEX.md" in index["indexes"]
    assert "openmontage/skills/INDEX.md" in index["indexes"]
    assert "pixelle/pixelle_video/agents/contracts.py" in index["runtime_modules"]
    assert "pixelle/pixelle_video/pipelines/adaptive_video_export.py" in index["runtime_modules"]
    assert "verify.ps1" in index["commands"]
    assert index["product_registry"] == "pixelle/data/products.index.json"
    assert index["asset_manifest"] == "pixelle/data/assets.manifest.json"


def test_project_index_validation_reports_missing_paths():
    index = load_project_index(ROOT)
    broken = dict(index)
    broken["runtime_modules"] = [*index["runtime_modules"], "missing/module.py"]

    assert "missing/module.py" in validate_project_index(ROOT, broken)
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_project_index.py -q
```

Expected: FAIL because `pixelle_video.indexing.project_index` and `PROJECT_INDEX.json` do not exist.

- [ ] **Step 3: Create indexing package and generator**

Create `pixelle/pixelle_video/indexing/__init__.py`:

```python
"""Indexing utilities for E2E product-video orchestration."""
```

Create `pixelle/pixelle_video/indexing/project_index.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


ONBOARDING_DOCS = (
    "START_HERE.md",
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
)

INDEXES = (
    "docs/superpowers/INDEX.md",
    "docs/memory-glossary.md",
    "openmontage/skills/INDEX.md",
    "openmontage/PROJECT_CONTEXT.md",
    "openmontage/AGENT_GUIDE.md",
)

RUNTIME_MODULES = (
    "pixelle/pixelle_video/agents/contracts.py",
    "pixelle/pixelle_video/agents/router.py",
    "pixelle/pixelle_video/pipelines/adaptive_video_export.py",
    "pixelle/pixelle_video/agents/editor.py",
    "pixelle/pixelle_video/pipelines/native_koc.py",
    "pixelle/pixelle_video/services/qa.py",
    "pixelle/pixelle_video/services/compliance.py",
    "pixelle/pixelle_video/services/taste_critic.py",
)

COMMANDS = (
    "verify.ps1",
    "pixelle/run_editor.py",
    "pixelle/run_aloe_brain.py",
)


def _existing(root: Path, paths: tuple[str, ...]) -> list[str]:
    return [path for path in paths if (root / path).exists()]


def generate_project_index(root: Path) -> dict[str, Any]:
    root = Path(root)
    return {
        "schema_version": 1,
        "canonical_branch": "phase1-test-net",
        "onboarding_docs": _existing(root, ONBOARDING_DOCS),
        "indexes": _existing(root, INDEXES),
        "runtime_modules": _existing(root, RUNTIME_MODULES),
        "commands": _existing(root, COMMANDS),
        "product_registry": "pixelle/data/products.index.json",
        "asset_manifest": "pixelle/data/assets.manifest.json",
        "run_root": "pixelle/runs",
        "e2e_spec": "docs/superpowers/specs/2026-07-04-e2e-orchestrator-foundation-design.md",
    }


def validate_project_index(root: Path, index: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    missing: list[str] = []
    path_fields = (
        "onboarding_docs",
        "indexes",
        "runtime_modules",
        "commands",
    )
    for field in path_fields:
        for value in index.get(field, ()):
            if not (root / str(value)).exists():
                missing.append(str(value))
    for field in ("product_registry", "asset_manifest", "e2e_spec"):
        value = index.get(field)
        if value and not (root / str(value)).exists():
            missing.append(str(value))
    return missing


def load_project_index(root: Path) -> dict[str, Any]:
    return json.loads((Path(root) / "PROJECT_INDEX.json").read_text(encoding="utf-8"))


def write_project_index(root: Path) -> Path:
    root = Path(root)
    path = root / "PROJECT_INDEX.json"
    path.write_text(
        json.dumps(generate_project_index(root), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return path
```

- [ ] **Step 4: Generate and commit `PROJECT_INDEX.json`**

Run a one-line module command from repo root:

```powershell
pixelle\.venv\Scripts\python -c "from pathlib import Path; from pixelle_video.indexing.project_index import write_project_index; write_project_index(Path('.'))"
```

Expected: creates `PROJECT_INDEX.json` with schema version 1 and current repo paths.

- [ ] **Step 5: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_project_index.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add PROJECT_INDEX.json pixelle/pixelle_video/indexing/__init__.py pixelle/pixelle_video/indexing/project_index.py pixelle/tests/test_project_index.py
git commit -m "feat: add generated project index"
```

---

### Task 3: Product Registry With snail_serum

**Files:**
- Create: `pixelle/data/products.index.json`
- Create: `pixelle/pixelle_video/indexing/products.py`
- Create: `pixelle/tests/test_product_index.py`

**Interfaces:**
- Produces:
  - `load_products(root: Path) -> dict`
  - `get_product(root: Path, product_id: str) -> dict`
  - `validate_products(root: Path, products: Mapping[str, Any]) -> list[str]`
- Consumes: `products.index.json`.

- [ ] **Step 1: Write the failing product-registry tests**

Create `pixelle/tests/test_product_index.py`:

```python
from pathlib import Path

import pytest

from pixelle_video.indexing.products import get_product, load_products, validate_products


ROOT = Path(__file__).resolve().parents[2]


def test_snail_serum_product_is_canonical_and_has_visual_identity():
    product = get_product(ROOT, "snail_serum")

    assert product["id"] == "snail_serum"
    assert product["display_name"] == "Serum Ốc Sên Beauty Visage"
    assert product["listing_visual_identity"]["palette"] == ["cream", "navy", "gold"]
    assert product["listing_visual_identity"]["tone"] == "soft skincare trust"
    assert product["listing_visual_identity"]["reference_image_order"]


def test_product_registry_validation_requires_listing_visual_identity():
    products = load_products(ROOT)
    broken = dict(products)
    broken["snail_serum"] = dict(products["snail_serum"])
    broken["snail_serum"].pop("listing_visual_identity")

    errors = validate_products(ROOT, broken)

    assert "snail_serum.listing_visual_identity missing" in errors


def test_unknown_product_raises_key_error():
    with pytest.raises(KeyError):
        get_product(ROOT, "serum_oc_sen")
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_product_index.py -q
```

Expected: FAIL because product registry code and data do not exist.

- [ ] **Step 3: Create product registry data**

Create directory `pixelle/data` if absent.

Create `pixelle/data/products.index.json`:

```json
{
  "schema_version": 1,
  "products": {
    "snail_serum": {
      "id": "snail_serum",
      "display_name": "Serum Ốc Sên Beauty Visage",
      "category": "skincare_serum",
      "market": "Shopee VN",
      "brand": "Beauty Visage",
      "origin": "Russia",
      "listing_context": {
        "status": "local_evidence_only",
        "source_note": "Derived from local snail-serum assets and oc sen listing text; current shop stats require human verification."
      },
      "listing_visual_identity": {
        "palette": ["cream", "navy", "gold"],
        "tone": "soft skincare trust",
        "typography_notes": "Vietnamese clean sans, restrained headline density, avoid all-caps spam.",
        "reference_image_order": ["sn_hero.png", "sn_pain.png", "sn_quality.png", "sn_usage.png", "sn_review.png"]
      },
      "brain_data": [],
      "vo_scripts": [
        "openmontage/vieneu/gen_snail.py",
        "openmontage/vieneu/gen_snail2.py",
        "openmontage/vieneu/gen_snfix.py"
      ],
      "latest_outputs": [
        "openmontage/remotion-composer/out/SnailSerum_trial_BrandFilm7.mp4"
      ],
      "compliance_notes": [
        "Treat shop stats, sold count, return duration, and ingredients beyond local listing text as needs_verify.",
        "Prefer soft cosmetic copy: giúp cấp ẩm, hỗ trợ làm dịu, da mềm mượt hơn."
      ]
    }
  }
}
```

- [ ] **Step 4: Create product registry loader**

Create `pixelle/pixelle_video/indexing/products.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


PRODUCTS_PATH = Path("pixelle/data/products.index.json")


def load_products(root: Path) -> dict[str, Any]:
    data = json.loads((Path(root) / PRODUCTS_PATH).read_text(encoding="utf-8"))
    return dict(data.get("products", {}))


def get_product(root: Path, product_id: str) -> dict[str, Any]:
    products = load_products(root)
    if product_id not in products:
        raise KeyError(product_id)
    return dict(products[product_id])


def validate_products(root: Path, products: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    errors: list[str] = []
    for product_id, product in products.items():
        if product_id != product.get("id"):
            errors.append(f"{product_id}.id mismatch")
        if not product.get("display_name"):
            errors.append(f"{product_id}.display_name missing")
        if not product.get("listing_visual_identity"):
            errors.append(f"{product_id}.listing_visual_identity missing")
        for script in product.get("vo_scripts", ()):
            if not (root / script).exists():
                errors.append(f"{product_id}.vo_scripts missing {script}")
        for output in product.get("latest_outputs", ()):
            if output and not (root / output).exists():
                errors.append(f"{product_id}.latest_outputs missing {output}")
    return errors
```

- [ ] **Step 5: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_product_index.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add pixelle/data/products.index.json pixelle/pixelle_video/indexing/products.py pixelle/tests/test_product_index.py
git commit -m "feat: add product registry"
```

---

### Task 4: Asset Manifest And Gap Report

**Files:**
- Create: `pixelle/data/assets.manifest.json`
- Create: `pixelle/pixelle_video/indexing/assets.py`
- Create: `pixelle/tests/test_asset_manifest.py`

**Interfaces:**
- Produces:
  - `load_asset_manifest(root: Path) -> dict`
  - `validate_asset_manifest(root: Path, manifest: Mapping[str, Any]) -> list[str]`
  - `asset_gap_report(root: Path, product_id: str) -> dict`
- Consumes: product registry from Task 3.

- [ ] **Step 1: Write the failing asset-manifest tests**

Create `pixelle/tests/test_asset_manifest.py`:

```python
from pathlib import Path

from pixelle_video.indexing.assets import (
    asset_gap_report,
    load_asset_manifest,
    validate_asset_manifest,
)


ROOT = Path(__file__).resolve().parents[2]


def test_asset_manifest_validates_existing_paths():
    manifest = load_asset_manifest(ROOT)

    assert validate_asset_manifest(ROOT, manifest) == []


def test_snail_serum_asset_gap_report_splits_present_and_missing():
    report = asset_gap_report(ROOT, "snail_serum")

    assert report["product_id"] == "snail_serum"
    assert "snail_product_cutout" in report["present_asset_ids"]
    assert "snail_native_koc_footage" in report["missing_required_asset_ids"]
    assert "snail_final_vo" in report["generatable_asset_ids"]


def test_asset_gap_report_marks_vieneu_vo_as_generatable_not_human_blocked():
    report = asset_gap_report(ROOT, "snail_serum")

    assert "snail_final_vo" not in report["human_gate_asset_ids"]
    assert report["generation_options"]["snail_final_vo"]["provider"] == "vieneu"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_asset_manifest.py -q
```

Expected: FAIL because asset manifest code and data do not exist.

- [ ] **Step 3: Create asset manifest**

Create `pixelle/data/assets.manifest.json`:

```json
{
  "schema_version": 1,
  "assets": {
    "snail_product_cutout": {
      "product_id": "snail_serum",
      "kind": "product_cutout",
      "path": "openmontage/remotion-composer/public/cut_snail_full.png",
      "status": "present",
      "provenance": "local_asset"
    },
    "snail_hero_image": {
      "product_id": "snail_serum",
      "kind": "listing_image",
      "path": "openmontage/remotion-composer/public/sn_hero.png",
      "status": "present",
      "provenance": "local_asset"
    },
    "snail_native_koc_footage": {
      "product_id": "snail_serum",
      "kind": "native_koc_footage",
      "path": "",
      "status": "missing",
      "provenance": "needs_capture_or_source",
      "human_gate": "provide footage or approve generated replacement"
    },
    "snail_final_vo": {
      "product_id": "snail_serum",
      "kind": "voiceover",
      "path": "",
      "status": "generatable",
      "provenance": "vieneu_local",
      "generation": {
        "provider": "vieneu",
        "voice_recommendation": "Ngọc Lan",
        "requires_token_api": false
      }
    }
  }
}
```

- [ ] **Step 4: Create asset loader and gap report**

Create `pixelle/pixelle_video/indexing/assets.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from pixelle_video.indexing.products import get_product


ASSETS_PATH = Path("pixelle/data/assets.manifest.json")


def load_asset_manifest(root: Path) -> dict[str, Any]:
    return json.loads((Path(root) / ASSETS_PATH).read_text(encoding="utf-8"))


def validate_asset_manifest(root: Path, manifest: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    errors: list[str] = []
    for asset_id, asset in manifest.get("assets", {}).items():
        status = asset.get("status")
        path = asset.get("path", "")
        if status == "present" and (not path or not (root / path).exists()):
            errors.append(f"{asset_id}.path missing")
        if status == "generatable" and not asset.get("generation"):
            errors.append(f"{asset_id}.generation missing")
        if status not in {"present", "missing", "generatable"}:
            errors.append(f"{asset_id}.status invalid")
    return errors


def asset_gap_report(root: Path, product_id: str) -> dict[str, Any]:
    get_product(root, product_id)
    manifest = load_asset_manifest(root)
    present: list[str] = []
    missing_required: list[str] = []
    generatable: list[str] = []
    human_gate: list[str] = []
    generation_options: dict[str, Any] = {}

    for asset_id, asset in manifest.get("assets", {}).items():
        if asset.get("product_id") != product_id:
            continue
        status = asset.get("status")
        if status == "present":
            present.append(asset_id)
        elif status == "generatable":
            generatable.append(asset_id)
            generation_options[asset_id] = dict(asset.get("generation", {}))
        elif status == "missing":
            missing_required.append(asset_id)
            if asset.get("human_gate"):
                human_gate.append(asset_id)

    return {
        "product_id": product_id,
        "present_asset_ids": present,
        "missing_required_asset_ids": missing_required,
        "generatable_asset_ids": generatable,
        "human_gate_asset_ids": human_gate,
        "generation_options": generation_options,
    }
```

- [ ] **Step 5: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_asset_manifest.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add pixelle/data/assets.manifest.json pixelle/pixelle_video/indexing/assets.py pixelle/tests/test_asset_manifest.py
git commit -m "feat: add asset manifest gap report"
```

---

### Task 5: Cheap Index Validation In verify.ps1

**Files:**
- Create: `pixelle/pixelle_video/indexing/validate.py`
- Modify: `verify.ps1`
- Create: `pixelle/tests/test_index_validate_cli.py`

**Interfaces:**
- Consumes:
  - `generate_project_index(root)`
  - `load_project_index(root)`
  - `validate_project_index(root, index)`
  - `load_products(root)`
  - `validate_products(root, products)`
  - `load_asset_manifest(root)`
  - `validate_asset_manifest(root, manifest)`
- Produces:
  - `validate_all(root: Path) -> list[str]`
  - CLI `python -m pixelle_video.indexing.validate`

- [ ] **Step 1: Write the failing validation CLI tests**

Create `pixelle/tests/test_index_validate_cli.py`:

```python
import subprocess
from pathlib import Path

from pixelle_video.indexing.validate import validate_all


ROOT = Path(__file__).resolve().parents[2]


def test_validate_all_returns_no_errors():
    assert validate_all(ROOT) == []


def test_validate_module_cli_exits_zero():
    result = subprocess.run(
        [str(ROOT / "pixelle/.venv/Scripts/python.exe"), "-m", "pixelle_video.indexing.validate"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "INDEX VALIDATION: OK" in result.stdout
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_index_validate_cli.py -q
```

Expected: FAIL because `pixelle_video.indexing.validate` does not exist.

- [ ] **Step 3: Create validation module**

Create `pixelle/pixelle_video/indexing/validate.py`:

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from pixelle_video.indexing.assets import load_asset_manifest, validate_asset_manifest
from pixelle_video.indexing.products import load_products, validate_products
from pixelle_video.indexing.project_index import (
    generate_project_index,
    load_project_index,
    validate_project_index,
)


def validate_all(root: Path) -> list[str]:
    root = Path(root)
    errors: list[str] = []

    generated = generate_project_index(root)
    committed = load_project_index(root)
    if committed != generated:
        errors.append("PROJECT_INDEX.json stale")
        errors.append(json.dumps({"expected": generated, "actual": committed}, ensure_ascii=False, sort_keys=True))

    errors.extend(validate_project_index(root, committed))
    errors.extend(validate_products(root, load_products(root)))
    errors.extend(validate_asset_manifest(root, load_asset_manifest(root)))
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    root = Path.cwd()
    errors = validate_all(root)
    if errors:
        print("INDEX VALIDATION: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("INDEX VALIDATION: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Update verify.ps1 with cheap validation**

Modify `verify.ps1`:

```powershell
Write-Host "[2/5] index validation" -ForegroundColor Cyan
& $py -m pixelle_video.indexing.validate
if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  index validation FAILED" -ForegroundColor Red }

Write-Host "[3/5] qa self-test" -ForegroundColor Cyan
& $py -m pixelle_video.services.qa | Out-Null
if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  qa self-test FAILED" -ForegroundColor Red }

Write-Host "[4/5] remotion typecheck (tsc --noEmit)" -ForegroundColor Cyan
```

Also renumber the smoke render section to `[5/5]`.

- [ ] **Step 5: Run focused validation tests**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_index_validate_cli.py pixelle\tests\test_project_index.py pixelle\tests\test_product_index.py pixelle\tests\test_asset_manifest.py -q
```

Expected: PASS.

- [ ] **Step 6: Run cheap validator directly**

Run:

```powershell
pixelle\.venv\Scripts\python -m pixelle_video.indexing.validate
```

Expected output contains:

```text
INDEX VALIDATION: OK
```

- [ ] **Step 7: Commit**

```powershell
git add verify.ps1 pixelle/pixelle_video/indexing/validate.py pixelle/tests/test_index_validate_cli.py
git commit -m "feat: wire cheap index validation"
```

---

## Final Verification For Phase A

After all tasks are complete, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
```

Expected final line:

```text
VERIFY: GREEN
```

If the full smoke render is blocked by local PowerShell or font/network policy, run this fallback and report the limitation:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1 -NoRender
```

Expected final line:

```text
VERIFY: GREEN
```

## Self-Review Checklist

- Spec coverage: Phase A0 reconciliation is Task 1; generated project index is Task 2; product registry and `listing_visual_identity` are Task 3; asset manifest and snail-serum gap report are Task 4; cheap verify extension is Task 5.
- Placeholder scan: this plan contains no deferred implementation markers and each task has exact files, test commands, and code blocks.
- Type consistency: `generate_project_index`, `load_project_index`, `validate_project_index`, `load_products`, `get_product`, `validate_products`, `load_asset_manifest`, `validate_asset_manifest`, `asset_gap_report`, and `validate_all` are defined before use by later tasks.

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-04-e2e-orchestrator-phase-a.md`. Two execution options:

**1. Subagent-Driven (recommended)** - dispatch a fresh subagent per task, review between tasks, fast iteration.

**2. Inline Execution** - execute tasks in this session using executing-plans, batch execution with checkpoints.
