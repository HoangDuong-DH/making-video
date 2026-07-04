# E2E Orchestrator Phase B Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the zero-token runtime orchestrator dry-run path: product id in, durable run directory and report out, with context capsule, asset-gap, route plan, human gates, and append-only ADAS eval-store seed.

**Architecture:** Add a focused `pixelle_video.orchestrator` package that wraps Phase A indexes and the existing `ContextCapsule`/`route_agents` contracts. Phase B does not render; it decides renderability and blocks `snail_serum` on missing native footage with a useful report. CLI root resolution uses `find_repo_root()` so it works from repo root or `pixelle/`.

**Tech Stack:** Python 3 standard library, dataclasses/typing/pathlib/json, existing `pixelle_video.indexing` package, existing `pixelle_video.agents` contracts/router, append-only `adas_domains.video_plan_authoring.eval_store`, pytest, PowerShell `verify.ps1`.

## Global Constraints

- Build on `pixelle/pixelle_video/agents/contracts.py`, `pixelle/pixelle_video/agents/router.py`, and `pixelle/pixelle_video/pipelines/adaptive_video_export.py`; do not create parallel context or router formats.
- Product ids are canonical ASCII; the first required id is `snail_serum`.
- Product display names may contain Vietnamese text; `snail_serum.display_name` is `Serum Ốc Sên Beauty Visage`.
- Run directories live under `pixelle/runs/<product_id>/<run_id>/` and are gitignored runtime artifacts.
- `report.json` records absolute paths for the run directory and requested output path.
- Missing machine-local media may warn, but missing required product footage is a human gate and makes the dry-run blocked.
- VieNeu VO generation is allowed later as a local zero-token step; Phase B only reports whether the manifest says VO is generatable.
- Semantic or vision patching is off by default. Phase B must not call an LLM or render engine.
- The eval-store is append-only JSONL. Phase B appends a seed record with `human_rating=None`; it does not mutate previous records.
- Human-gate pending is a valid successful CLI end state when render is not allowed.
- CLI JSON output must be Windows-safe: reconfigure stdout/stderr to UTF-8 and run subprocess CLI tests with `PYTHONIOENCODING=utf-8`.
- Generated project index keeps path commands in `commands` and importable module commands in `module_commands`; module command strings are not path-validated.

---

## File Structure

- Create `pixelle/pixelle_video/orchestrator/__init__.py`.
- Create `pixelle/pixelle_video/orchestrator/run_state.py` for run id and run directory helpers.
- Create `pixelle/pixelle_video/orchestrator/context.py` for building `ContextCapsule` from product registry and asset manifest.
- Create `pixelle/pixelle_video/orchestrator/reporting.py` for report dataclasses and JSON persistence.
- Create `pixelle/pixelle_video/orchestrator/eval_seed.py` for append-only ADAS seed writing.
- Create `pixelle/pixelle_video/orchestrator/run_product_video.py` for orchestration API and CLI.
- Create `pixelle/tests/test_orchestrator_run_state.py`.
- Create `pixelle/tests/test_orchestrator_context.py`.
- Create `pixelle/tests/test_orchestrator_report.py`.
- Create `pixelle/tests/test_orchestrator_cli.py`.
- Modify `pixelle/pixelle_video/indexing/project_index.py` to include the orchestrator CLI in generated commands/runtime modules.
- Modify `PROJECT_INDEX.json` by rerunning the generator.
- Modify `pixelle/pixelle_video/indexing/validate.py` to include an orchestrator dry-run check in cheap validation.
- Modify `verify.ps1` label `[2/5]` from `index validation` to `index + orchestrator validation`.
- Modify `docs/superpowers/INDEX.md` to add this plan row and Phase B status.

---

### Task 1: Run Directory Helpers

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/__init__.py`
- Create: `pixelle/pixelle_video/orchestrator/run_state.py`
- Create: `pixelle/tests/test_orchestrator_run_state.py`

**Interfaces:**
- Produces:
  - `make_run_id(now: datetime | None = None) -> str`
  - `run_dir_for(root: Path, product_id: str, run_id: str) -> Path`
  - `ensure_run_dir(root: Path, product_id: str, run_id: str) -> Path`
- Consumes: no earlier Phase B code.

- [ ] **Step 1: Write the failing test**

Create `pixelle/tests/test_orchestrator_run_state.py`:

```python
from datetime import datetime, timezone
from pathlib import Path

from pixelle_video.orchestrator.run_state import ensure_run_dir, make_run_id, run_dir_for


def test_make_run_id_is_stable_ascii_timestamp():
    now = datetime(2026, 7, 4, 8, 9, 10, tzinfo=timezone.utc)

    assert make_run_id(now) == "20260704T080910Z"


def test_run_dir_uses_product_id_and_run_id_under_pixelle_runs(tmp_path: Path):
    path = run_dir_for(tmp_path, "snail_serum", "20260704T080910Z")

    assert path == tmp_path / "pixelle" / "runs" / "snail_serum" / "20260704T080910Z"


def test_ensure_run_dir_creates_directory(tmp_path: Path):
    path = ensure_run_dir(tmp_path, "snail_serum", "run_a")

    assert path.is_dir()
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_run_state.py -q
```

Expected: FAIL with `ModuleNotFoundError: No module named 'pixelle_video.orchestrator'`.

- [ ] **Step 3: Create the package and helper module**

Create `pixelle/pixelle_video/orchestrator/__init__.py`:

```python
"""Runtime orchestration for E2E product-video runs."""
```

Create `pixelle/pixelle_video/orchestrator/run_state.py`:

```python
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def make_run_id(now: datetime | None = None) -> str:
    value = now or datetime.now(timezone.utc)
    value = value.astimezone(timezone.utc)
    return value.strftime("%Y%m%dT%H%M%SZ")


def run_dir_for(root: Path, product_id: str, run_id: str) -> Path:
    return Path(root) / "pixelle" / "runs" / product_id / run_id


def ensure_run_dir(root: Path, product_id: str, run_id: str) -> Path:
    path = run_dir_for(root, product_id, run_id)
    path.mkdir(parents=True, exist_ok=True)
    return path
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_run_state.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add pixelle/pixelle_video/orchestrator/__init__.py pixelle/pixelle_video/orchestrator/run_state.py pixelle/tests/test_orchestrator_run_state.py
git commit -m "feat: add orchestrator run directory helpers"
```

---

### Task 2: Context Capsule Builder

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/context.py`
- Create: `pixelle/tests/test_orchestrator_context.py`

**Interfaces:**
- Consumes:
  - `get_product(root, product_id) -> dict`
  - `asset_gap_report(root, product_id) -> dict`
  - `ContextCapsule`
- Produces:
  - `build_product_context_capsule(root: Path, product_id: str) -> ContextCapsule`

- [ ] **Step 1: Write the failing context tests**

Create `pixelle/tests/test_orchestrator_context.py`:

```python
from pathlib import Path

from pixelle_video.orchestrator.context import build_product_context_capsule


ROOT = Path(__file__).resolve().parents[2]


def test_context_capsule_reuses_existing_contract_for_product_video():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert capsule.task_intent == "product_video_from_listing"
    assert capsule.product_context["id"] == "snail_serum"
    assert capsule.product_context["display_name"] == "Serum Ốc Sên Beauty Visage"
    assert capsule.product_context["listing_visual_identity"]["palette"] == ["cream", "navy", "gold"]
    assert capsule.product_context["listing_text"]


def test_context_capsule_includes_asset_gap_evidence_without_rendering():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert "snail_product_cutout" in capsule.assets
    assert capsule.product_context["asset_gap"]["missing_required_asset_ids"] == [
        "snail_native_koc_footage"
    ]
    assert capsule.product_context["asset_gap"]["generatable_asset_ids"] == ["snail_final_vo"]


def test_quality_bar_is_derived_from_product_identity():
    capsule = build_product_context_capsule(ROOT, "snail_serum")

    assert capsule.product_context["display_name"] in capsule.quality_bar["video_read"]
    assert "cream/navy/gold" in capsule.quality_bar["video_read"]
    assert capsule.product_context["listing_visual_identity"]["tone"] in capsule.quality_bar["video_read"]
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_context.py -q
```

Expected: FAIL with `ModuleNotFoundError` for `pixelle_video.orchestrator.context`.

- [ ] **Step 3: Implement context builder**

Create `pixelle/pixelle_video/orchestrator/context.py`:

```python
from __future__ import annotations

from pathlib import Path

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.indexing.assets import asset_gap_report
from pixelle_video.indexing.products import get_product


def _listing_text(product: dict) -> str:
    identity = product.get("listing_visual_identity", {})
    notes = "; ".join(product.get("compliance_notes", ()))
    return (
        f"{product.get('display_name', product.get('id'))}. "
        f"Brand: {product.get('brand', '')}. "
        f"Category: {product.get('category', '')}. "
        f"Market: {product.get('market', '')}. "
        f"Origin: {product.get('origin', '')}. "
        f"Visual tone: {identity.get('tone', '')}. "
        f"Compliance notes: {notes}"
    ).strip()


def _quality_bar(product: dict) -> dict:
    identity = product.get("listing_visual_identity", {})
    palette = "/".join(identity.get("palette", ()))
    display_name = product.get("display_name", product.get("id", "product"))
    category = product.get("category", "product")
    market = product.get("market", "")
    tone = identity.get("tone", "product-specific trust")
    return {
        "video_read": f"{display_name} cho {category} {market}, tông {palette}, nghiêng {tone}.",
        "shot_variance": 6,
        "motion_energy": 5,
        "visual_density": 4,
    }


def build_product_context_capsule(root: Path, product_id: str) -> ContextCapsule:
    product = get_product(root, product_id)
    gap = asset_gap_report(root, product_id)
    present_assets = tuple(gap["present_asset_ids"])
    product_context = {
        **product,
        "listing_text": _listing_text(product),
        "asset_gap": gap,
        "provenance": {
            "product": "confirmed",
            "listing_visual_identity": "confirmed",
            "listing_text": "inferred",
            "asset_gap": "confirmed",
        },
    }
    return ContextCapsule(
        task_intent="product_video_from_listing",
        product_context=product_context,
        assets=present_assets,
        prior_outputs=tuple(product.get("latest_outputs", ())),
        quality_bar=_quality_bar(product),
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_context.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add pixelle/pixelle_video/orchestrator/context.py pixelle/tests/test_orchestrator_context.py
git commit -m "feat: build product context capsule"
```

---

### Task 3: Report Persistence And Renderability Decision

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/reporting.py`
- Create: `pixelle/tests/test_orchestrator_report.py`

**Interfaces:**
- Consumes:
  - `ContextCapsule`
  - `AgentPlan`
  - `asset_gap` stored in `capsule.product_context["asset_gap"]`
- Produces:
  - `human_gates_from_capsule(capsule: ContextCapsule) -> list[dict[str, str]]`
  - `render_allowed(capsule: ContextCapsule, human_gates: list[dict[str, str]]) -> bool`
  - `write_json(path: Path, data: Mapping[str, Any]) -> None`
  - `build_run_report(...) -> dict[str, Any]`

- [ ] **Step 1: Write the failing report tests**

Create `pixelle/tests/test_orchestrator_report.py`:

```python
import json
from pathlib import Path

from pixelle_video.agents.router import route_agents
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.reporting import (
    build_run_report,
    human_gates_from_capsule,
    render_allowed,
    write_json,
)


ROOT = Path(__file__).resolve().parents[2]


def test_human_gates_block_missing_required_footage_but_not_generatable_vo():
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    gates = human_gates_from_capsule(capsule)

    assert {
        "code": "MISSING_REQUIRED_ASSET",
        "asset_id": "snail_native_koc_footage",
        "status": "pending",
    } in gates
    assert not [gate for gate in gates if gate.get("asset_id") == "snail_final_vo"]
    assert render_allowed(capsule, gates) is False


def test_build_run_report_records_absolute_paths_and_blocked_status(tmp_path: Path):
    capsule = build_product_context_capsule(ROOT, "snail_serum")
    plan = route_agents(capsule)
    gates = human_gates_from_capsule(capsule)
    run_dir = tmp_path / "pixelle" / "runs" / "snail_serum" / "run_a"
    out_path = tmp_path / "snail.mp4"

    report = build_run_report(
        product_id="snail_serum",
        run_id="run_a",
        run_dir=run_dir,
        output_path=out_path,
        capsule=capsule,
        agent_plan=plan,
        human_gates=gates,
        eval_store_path=run_dir / "eval_store.jsonl",
        eval_record={"product": "snail_serum"},
    )

    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report["paths"]["run_dir"] == str(run_dir.resolve())
    assert report["paths"]["output_path"] == str(out_path.resolve())
    assert report["human_gates"] == gates


def test_write_json_creates_parent_and_preserves_vietnamese_text(tmp_path: Path):
    path = tmp_path / "run" / "report.json"

    write_json(path, {"display_name": "Serum Ốc Sên Beauty Visage"})

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["display_name"] == "Serum Ốc Sên Beauty Visage"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_report.py -q
```

Expected: FAIL with missing `pixelle_video.orchestrator.reporting`.

- [ ] **Step 3: Implement report helpers**

Create `pixelle/pixelle_video/orchestrator/reporting.py`:

```python
from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from pixelle_video.agents.contracts import AgentPlan, ContextCapsule


def _plain(value: Any) -> Any:
    if is_dataclass(value):
        return _plain(asdict(value))
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, tuple | list):
        return [_plain(item) for item in value]
    return value


def human_gates_from_capsule(capsule: ContextCapsule) -> list[dict[str, str]]:
    gap = capsule.product_context.get("asset_gap", {})
    gates: list[dict[str, str]] = []
    for asset_id in gap.get("missing_required_asset_ids", ()):
        gates.append(
            {
                "code": "MISSING_REQUIRED_ASSET",
                "asset_id": str(asset_id),
                "status": "pending",
            }
        )
    if capsule.product_context.get("listing_context", {}).get("status") != "verified":
        gates.append(
            {
                "code": "LISTING_VERIFICATION_REQUIRED",
                "status": "pending",
            }
        )
    gates.append({"code": "ADAS_HUMAN_RATING_PENDING", "status": "pending"})
    return gates


def render_allowed(capsule: ContextCapsule, human_gates: Sequence[Mapping[str, str]]) -> bool:
    blocking_codes = {"MISSING_REQUIRED_ASSET", "LISTING_VERIFICATION_REQUIRED"}
    return not any(gate.get("code") in blocking_codes for gate in human_gates)


def write_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_run_report(
    *,
    product_id: str,
    run_id: str,
    run_dir: Path,
    output_path: Path,
    capsule: ContextCapsule,
    agent_plan: AgentPlan,
    human_gates: Sequence[Mapping[str, str]],
    eval_store_path: Path,
    eval_record: Mapping[str, Any],
) -> dict[str, Any]:
    allowed = render_allowed(capsule, human_gates)
    return {
        "schema_version": 1,
        "product_id": product_id,
        "run_id": run_id,
        "status": "ready_to_render" if allowed else "blocked",
        "render_allowed": allowed,
        "paths": {
            "run_dir": str(Path(run_dir).resolve()),
            "output_path": str(Path(output_path).resolve()),
            "eval_store": str(Path(eval_store_path).resolve()),
        },
        "context_capsule": _plain(capsule),
        "agent_plan": _plain(agent_plan),
        "asset_gap": _plain(capsule.product_context.get("asset_gap", {})),
        "human_gates": _plain(list(human_gates)),
        "eval_store_seed": _plain(eval_record),
        "attempts": [],
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_report.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add pixelle/pixelle_video/orchestrator/reporting.py pixelle/tests/test_orchestrator_report.py
git commit -m "feat: add orchestrator report helpers"
```

---

### Task 4: Orchestrator API, CLI, And ADAS Seed

**Files:**
- Create: `pixelle/pixelle_video/orchestrator/eval_seed.py`
- Create: `pixelle/pixelle_video/orchestrator/run_product_video.py`
- Create: `pixelle/tests/test_orchestrator_cli.py`

**Interfaces:**
- Consumes:
  - `find_repo_root() -> Path`
  - `make_run_id`, `ensure_run_dir`
  - `build_product_context_capsule`
  - `route_agents`
  - `human_gates_from_capsule`, `build_run_report`, `write_json`
  - `adas_domains.video_plan_authoring.eval_store.record_outcome`
- Produces:
  - `seed_eval_store(store_path: Path, product_id: str, run_id: str, report_brief: Mapping[str, Any], report_plan: Mapping[str, Any]) -> dict[str, Any]`
  - `run_product_video(product_id: str, output_path: Path, root: Path | None = None, run_id: str | None = None, allow_render: bool = False, eval_store_path: Path | None = None) -> dict[str, Any]`
  - CLI: `python -m pixelle_video.orchestrator.run_product_video --product snail_serum --out <path> --run-id <id>`

- [ ] **Step 1: Write the failing CLI/API tests**

Create `pixelle/tests/test_orchestrator_cli.py`:

```python
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from adas_domains.video_plan_authoring.eval_store import load_eval_set
from pixelle_video.orchestrator.run_product_video import run_product_video


ROOT = Path(__file__).resolve().parents[2]


def _remove_run_dir(run_id: str) -> None:
    shutil.rmtree(ROOT / "pixelle" / "runs" / "snail_serum" / run_id, ignore_errors=True)


@pytest.fixture
def cleanup_run_dir():
    run_ids: list[str] = []

    def register(run_id: str) -> None:
        run_ids.append(run_id)
        _remove_run_dir(run_id)

    yield register

    for run_id in run_ids:
        _remove_run_dir(run_id)


def test_run_product_video_writes_blocked_report_and_eval_seed(tmp_path: Path, cleanup_run_dir):
    cleanup_run_dir("test_run")
    report = run_product_video(
        "snail_serum",
        tmp_path / "snail.mp4",
        root=ROOT,
        run_id="test_run",
        eval_store_path=tmp_path / "eval_store.jsonl",
    )

    report_path = Path(report["paths"]["run_dir"]) / "report.json"
    capsule_path = Path(report["paths"]["run_dir"]) / "context_capsule.json"
    route_path = Path(report["paths"]["run_dir"]) / "routing_decision.json"

    assert report["status"] == "blocked"
    assert report["render_allowed"] is False
    assert report_path.exists()
    assert capsule_path.exists()
    assert route_path.exists()
    assert report["eval_store_seed"]["human_rating"] is None

    records = load_eval_set(tmp_path / "eval_store.jsonl")
    assert len(records) == 1
    assert records[0]["brief"]["run_id"] == "test_run"
    assert records[0]["brief"]["product"] == "snail_serum"


def test_orchestrator_cli_works_from_pixelle_cwd(tmp_path: Path, cleanup_run_dir):
    cleanup_run_dir("cli_run")
    out_path = tmp_path / "snail.mp4"
    eval_path = tmp_path / "eval_store.jsonl"
    result = subprocess.run(
        [
            str(ROOT / "pixelle/.venv/Scripts/python.exe"),
            "-m",
            "pixelle_video.orchestrator.run_product_video",
            "--product",
            "snail_serum",
            "--out",
            str(out_path),
            "--run-id",
            "cli_run",
            "--eval-store",
            str(eval_path),
        ],
        cwd=ROOT / "pixelle",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr[-400:]
    payload = json.loads(result.stdout[result.stdout.index("{"):])
    assert payload["run_id"] == "cli_run"
    assert "Serum Ốc Sên Beauty Visage" in result.stdout
    assert payload["status"] == "blocked"
    assert payload["human_gates"]
    assert Path(payload["paths"]["run_dir"]).exists()
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_cli.py -q
```

Expected: FAIL with missing `pixelle_video.orchestrator.run_product_video`.

- [ ] **Step 3: Implement eval seed helper**

Create `pixelle/pixelle_video/orchestrator/eval_seed.py`:

```python
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from adas_domains.video_plan_authoring.eval_store import record_outcome


def seed_eval_store(
    store_path: Path,
    *,
    product_id: str,
    run_id: str,
    report_brief: Mapping[str, Any],
    report_plan: Mapping[str, Any],
) -> dict[str, Any]:
    brief = {"product": product_id, "run_id": run_id, **dict(report_brief)}
    plan = {"run_id": run_id, **dict(report_plan)}
    return record_outcome(
        store_path,
        product=product_id,
        brief=brief,
        plan=plan,
        render_path="",
        human_rating=None,
        human_notes="pending",
        taste_issues=[],
    )
```

- [ ] **Step 4: Implement orchestrator API and CLI**

Create `pixelle/pixelle_video/orchestrator/run_product_video.py`:

```python
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from pixelle_video.agents.router import route_agents
from pixelle_video.indexing.project_index import find_repo_root
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.eval_seed import seed_eval_store
from pixelle_video.orchestrator.reporting import (
    build_run_report,
    human_gates_from_capsule,
    render_allowed,
    write_json,
)
from pixelle_video.orchestrator.run_state import ensure_run_dir, make_run_id


def _default_eval_store(root: Path) -> Path:
    return root / "pixelle" / "runs" / "eval_store.jsonl"


def run_product_video(
    product_id: str,
    output_path: Path,
    *,
    root: Path | None = None,
    run_id: str | None = None,
    allow_render: bool = False,
    eval_store_path: Path | None = None,
) -> dict:
    root = Path(root) if root else find_repo_root()
    run_id = run_id or make_run_id()
    run_dir = ensure_run_dir(root, product_id, run_id)
    output_path = Path(output_path)
    eval_store_path = Path(eval_store_path) if eval_store_path else _default_eval_store(root)

    capsule = build_product_context_capsule(root, product_id)
    agent_plan = route_agents(capsule)
    gates = human_gates_from_capsule(capsule)
    allowed_to_render = render_allowed(capsule, gates)

    eval_record = seed_eval_store(
        eval_store_path,
        product_id=product_id,
        run_id=run_id,
        report_brief={
            "display_name": capsule.product_context.get("display_name"),
            "asset_gap": capsule.product_context.get("asset_gap", {}),
            "render_allowed": allowed_to_render,
        },
        report_plan={
            "agent_plan": {
                "task_intent": agent_plan.task_intent,
                "steps": [step.name for step in agent_plan.steps],
                "risks": list(agent_plan.risks),
            },
            "allow_render_requested": allow_render,
        },
    )
    report = build_run_report(
        product_id=product_id,
        run_id=run_id,
        run_dir=run_dir,
        output_path=output_path,
        capsule=capsule,
        agent_plan=agent_plan,
        human_gates=gates,
        eval_store_path=eval_store_path,
        eval_record=eval_record,
    )

    write_json(run_dir / "context_capsule.json", report["context_capsule"])
    write_json(run_dir / "routing_decision.json", report["agent_plan"])
    write_json(run_dir / "asset_gap.json", report["asset_gap"])
    write_json(run_dir / "human_gates.json", {"human_gates": report["human_gates"]})
    write_json(run_dir / "report.json", report)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Run an E2E product-video orchestration dry-run.")
    parser.add_argument("--product", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--eval-store")
    parser.add_argument("--allow-render", action="store_true")
    args = parser.parse_args(argv)

    report = run_product_video(
        args.product,
        Path(args.out),
        run_id=args.run_id,
        allow_render=args.allow_render,
        eval_store_path=Path(args.eval_store) if args.eval_store else None,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 5: Run test to verify it passes**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_cli.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add pixelle/pixelle_video/orchestrator/eval_seed.py pixelle/pixelle_video/orchestrator/run_product_video.py pixelle/tests/test_orchestrator_cli.py
git commit -m "feat: add product video orchestrator dry run"
```

---

### Task 5: Cheap Orchestrator Validation In verify.ps1

**Files:**
- Modify: `pixelle/pixelle_video/indexing/project_index.py`
- Modify: `PROJECT_INDEX.json`
- Modify: `pixelle/pixelle_video/indexing/validate.py`
- Modify: `verify.ps1`
- Modify: `docs/superpowers/INDEX.md`
- Modify: `pixelle/tests/test_index_validate_cli.py`
- Modify: `pixelle/tests/test_project_index.py`
- Create: `pixelle/tests/test_orchestrator_validate.py`

**Interfaces:**
- Consumes:
  - `run_product_video(product_id, output_path, root, run_id, eval_store_path) -> dict`
  - `generate_project_index(root) -> dict`
  - `validate_all(root) -> list[str]`
- Produces:
  - `validate_orchestrator_dry_run(root: Path) -> list[str]`
  - `verify.ps1` step `[2/5] index + orchestrator validation`

- [ ] **Step 1: Write the failing validation tests**

Create `pixelle/tests/test_orchestrator_validate.py`:

```python
from pathlib import Path

from pixelle_video.indexing.project_index import generate_project_index
from pixelle_video.indexing.validate import validate_all, validate_orchestrator_dry_run


ROOT = Path(__file__).resolve().parents[2]


def test_project_index_includes_orchestrator_runtime():
    index = generate_project_index(ROOT)

    assert "pixelle/pixelle_video/orchestrator/run_product_video.py" in index["runtime_modules"]
    assert "pixelle_video.orchestrator.run_product_video" in index["module_commands"]


def test_validate_orchestrator_dry_run_returns_no_errors():
    assert validate_orchestrator_dry_run(ROOT) == []


def test_validate_all_includes_orchestrator_dry_run():
    assert [error for error in validate_all(ROOT) if not error.startswith("warn:")] == []
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_validate.py -q
```

Expected: FAIL because project index does not list orchestrator and validator has no `validate_orchestrator_dry_run`.

- [ ] **Step 3: Update project index generator**

Modify `pixelle/pixelle_video/indexing/project_index.py`:

```python
RUNTIME_MODULES = (
    "pixelle/pixelle_video/agents/contracts.py",
    "pixelle/pixelle_video/agents/router.py",
    "pixelle/pixelle_video/pipelines/adaptive_video_export.py",
    "pixelle/pixelle_video/orchestrator/run_product_video.py",
    "pixelle/pixelle_video/agents/editor.py",
    "pixelle/pixelle_video/pipelines/native_koc.py",
    "pixelle/pixelle_video/services/qa.py",
    "pixelle/pixelle_video/services/compliance.py",
    "pixelle/pixelle_video/services/taste_critic.py",
)

COMMAND_PATHS = (
    "verify.ps1",
    "pixelle/run_editor.py",
    "pixelle/run_aloe_brain.py",
)

COMMAND_MODULES = (
    "pixelle_video.orchestrator.run_product_video",
)
```

Also update `generate_project_index()` so it returns:

```python
"commands": _existing(root, COMMAND_PATHS),
"module_commands": list(COMMAND_MODULES),
```

Keep `validate_project_index()` path-checking `commands`, but do not path-check
`module_commands`; they are importable module entrypoints, not filesystem paths.

Then regenerate `PROJECT_INDEX.json`:

```powershell
pixelle\.venv\Scripts\python -c "from pixelle_video.indexing.project_index import find_repo_root, write_project_index; write_project_index(find_repo_root())"
```

- [ ] **Step 4: Add orchestrator dry-run validation**

Modify `pixelle/pixelle_video/indexing/validate.py`:

```python
from tempfile import TemporaryDirectory

from pixelle_video.orchestrator.run_product_video import run_product_video


def validate_orchestrator_dry_run(root: Path) -> list[str]:
    errors: list[str] = []
    with TemporaryDirectory(prefix="koc_orchestrator_validate_") as tmp:
        tmp_path = Path(tmp)
        report = run_product_video(
            "snail_serum",
            tmp_path / "snail.mp4",
            root=root,
            run_id="verify_dry_run",
            eval_store_path=tmp_path / "eval_store.jsonl",
        )
        if report.get("product_id") != "snail_serum":
            errors.append("orchestrator dry-run product_id mismatch")
        if report.get("status") not in {"blocked", "ready_to_render"}:
            errors.append("orchestrator dry-run invalid status")
        if not report.get("human_gates"):
            errors.append("orchestrator dry-run missing human_gates")
        if not (Path(report["paths"]["run_dir"]) / "report.json").exists():
            errors.append("orchestrator dry-run missing report.json")
    return errors
```

Also append `errors.extend(validate_orchestrator_dry_run(root))` inside `validate_all`.

- [ ] **Step 5: Update verify label and docs index**

Modify `verify.ps1`:

```powershell
Write-Host "[2/5] index + orchestrator validation" -ForegroundColor Cyan
& $py -m pixelle_video.indexing.validate
if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  index + orchestrator validation FAILED" -ForegroundColor Red }
```

Modify `docs/superpowers/INDEX.md` by adding:

```markdown
| `plans/2026-07-04-e2e-orchestrator-phase-b.md` | Phase B implementation plan: runtime dry-run orchestrator, run artifacts, human gates, ADAS eval-store seed, cheap verify integration | **PLAN WRITTEN / IN IMPLEMENTATION** |
```

- [ ] **Step 6: Run focused tests**

Run:

```powershell
pixelle\.venv\Scripts\python -m pytest pixelle\tests\test_orchestrator_run_state.py pixelle\tests\test_orchestrator_context.py pixelle\tests\test_orchestrator_report.py pixelle\tests\test_orchestrator_cli.py pixelle\tests\test_orchestrator_validate.py pixelle\tests\test_index_validate_cli.py pixelle\tests\test_project_index.py pixelle\tests\test_verify_script.py -q
```

Expected: PASS.

- [ ] **Step 7: Run validator from both cwd locations**

Run:

```powershell
pixelle\.venv\Scripts\python -m pixelle_video.indexing.validate
```

Expected output contains:

```text
INDEX VALIDATION: OK
```

Run:

```powershell
Push-Location pixelle
.\.venv\Scripts\python -m pixelle_video.indexing.validate
Pop-Location
```

Expected output contains:

```text
INDEX VALIDATION: OK
```

- [ ] **Step 8: Commit**

```powershell
git add PROJECT_INDEX.json docs/superpowers/INDEX.md pixelle/pixelle_video/indexing/project_index.py pixelle/pixelle_video/indexing/validate.py pixelle/tests/test_orchestrator_validate.py verify.ps1
git commit -m "feat: validate orchestrator dry run"
```

---

## Final Verification For Phase B

After all tasks are complete, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1
```

Expected final line:

```text
VERIFY: GREEN
```

If local render is blocked by machine policy, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\verify.ps1 -NoRender
```

Expected final line:

```text
VERIFY: GREEN
```

## Self-Review Checklist

- Spec coverage: run directory, report absolute paths, context capsule reuse, rule-based agent plan, asset-gap before render, human-gate pending, append-only ADAS seed, zero-token default, cheap verify integration.
- Fresh-clone durability: missing machine-local media remains warn-only; missing required native footage is a human gate inside the orchestrator report, not an index validation failure.
- CLI durability: validator and orchestrator CLI work from repo root and from `pixelle/`.
- Placeholder scan: this plan contains no deferred implementation markers; each task has exact files, signatures, commands, and expected output.
- Type consistency: `make_run_id`, `run_dir_for`, `ensure_run_dir`, `build_product_context_capsule`, `human_gates_from_capsule`, `render_allowed`, `build_run_report`, `write_json`, `seed_eval_store`, `run_product_video`, and `validate_orchestrator_dry_run` are defined before later tasks use them.

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-04-e2e-orchestrator-phase-b.md`. Recommended execution is Subagent-Driven Development with one implementer/reviewer loop per task, because tasks have clear write sets and can be reviewed independently.
