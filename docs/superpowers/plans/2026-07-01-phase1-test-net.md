# Plan — Phase 1: Discipline foundation (regression test-net + verify gate)

**Goal:** Lock the deterministic core of the pipeline under tests so a fix can never silently break another
part again. Prove each test is real via red-green (revert logic → test fails). Add `verify.ps1` as the
"done" gate. NO product/engine behavior changes — only tests + tooling.

**Architecture:** pytest suite in `pixelle/tests/`; pure-logic units only (no mocks — the targets are pure
functions). Render/vision stay out of unit tests (smoke-tested by `verify.ps1`).

**Tech stack:** Python 3.13, pytest 8 (already in pyproject `[tool.pytest.ini_options]`; NOT yet installed
in the venv → Task 0 installs it). Run via the pixelle venv python.

**Global constraints (verbatim):**
- Tests import real modules; NO mocking of the code under test.
- Every test must FAIL if the target logic is reverted (red-green proof) — verified in Task 8.
- No network, no Remotion render, no Claude calls inside `pixelle/tests/`.
- Windows: run `pytest` via `.\.venv\Scripts\python -m pytest`.

---

## Task 0 — scaffold + install pytest  (2 min)
- File `pixelle/tests/__init__.py` = empty.
- File `pixelle/tests/conftest.py`:
```python
import sys, pathlib
# make `import pixelle_video...` work without an editable install
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
```
- Cmd: `cd pixelle ; .\.venv\Scripts\python -m pip install "pytest>=8" ; .\.venv\Scripts\python -m pytest -q`
- Expected: pytest runs, "no tests ran" (exit 5) — proves collection works.

## Task 1 — `pixelle/tests/test_paths.py`  (3 min)  [target: pixelle_video/paths.py]
Test functions + assertions:
- `test_default_is_sibling_openmontage`: no env → `remotion_dir()` endswith `openmontage\remotion-composer`; `public_dir()` == `remotion_dir()+"\public"`; `out_dir()` endswith `out`.
- `test_env_override(monkeypatch)`: `monkeypatch.setenv("KOC_REMOTION_DIR", r"X:\eng")` → `remotion_dir()=="X:\eng"`, `public_dir()==r"X:\eng\public"`.

## Task 2 — `pixelle/tests/test_compliance.py`  (5 min)  [target: services/compliance.py `lint`]
COMPLETE code:
```python
from pixelle_video.services.compliance import lint
def _spec(*caps): return {"shots": [{"caption": c} for c in caps], "cta": {}}

def test_forbidden_dac_tri():           assert lint(_spec("kem đặc trị mụn"))["ok"] is False
def test_forbidden_vinh_vien():         assert lint(_spec("tẩy lông vĩnh viễn"))["ok"] is False
def test_forbidden_tai_tao():           assert lint(_spec("serum tái tạo da"))["ok"] is False
def test_100pct_efficacy_blocked():     assert lint(_spec("hiệu quả 100%"))["ok"] is False
def test_100pct_origin_allowed():       assert lint(_spec("xuất xứ 100% Nga"))["ok"] is True
def test_price_is_warning_not_error():
    r = lint(_spec("chỉ 199.000đ hôm nay", "ưu đãi có hạn", "chính hãng"))
    assert r["ok"] is True and any("price" in w for w in r["warnings"])
def test_social_proof_not_flagged_as_price():
    r = lint(_spec("77.8k đánh giá", "ưu đãi có hạn", "freeship"))
    assert not any("price" in w for w in r["warnings"])
def test_clean_passes():
    assert lint(_spec("Lô hội dịu nhẹ", "ưu đãi có hạn", "chính hãng freeship"))["ok"] is True
```

## Task 3 — `pixelle/tests/test_normalize.py`  (4 min)  [target: pipelines/brief_to_native.normalize_native_data + _coerce_headline]
Test functions:
- `test_headline_string_to_list`: beat headline `"XIN CHÀO"` → `[{"t":"XIN CHÀO"}]`.
- `test_headline_list_of_str`: `["A","B"]` → `[{"t":"A"},{"t":"B"}]`; dict items pass through.
- `test_fillblend_invalid_coerced`: theme.fillBlend `"screen"` → `"rgba(20,90,60,0.16)"`; valid `"rgba(1,2,3,0.1)"` preserved.
- `test_strip_marker_pains`: pains `["✕ khô căng","• cay"]` → `["khô căng","cay"]`.
- `test_badges_clamped_to_3`: 4 badges → 3.
- `test_size_word_coerced`: size `"xl"` → int (from `_SIZE`, fallback 74).

## Task 4 — `pixelle/tests/test_editor_edits.py`  (5 min)  [target: agents/editor_edits.apply_edits — the beat-type GUARD added this session, ZERO coverage today]
COMPLETE code (uses minimal beats of each type):
```python
from pixelle_video.agents.editor_edits import apply_edits, editable_ops
def _data():
    return {"beats": [
        {"type": "footageCaption", "bottle": True, "size": 80, "badges": ["a","b"], "bottleYoff": 0},
        {"type": "painList"},
        {"type": "ingredientMacros", "items": []},
        {"type": "valueCards", "bottleH": 660},
        {"type": "trust", "stickerText": "XUẤT XỨ EU"},
        {"type": "cta", "urgency": "ƯU ĐÃI"},
    ]}
def _apply(op): return apply_edits(_data(), [op])

def test_set_size_only_footagecaption():
    _, ap, rej = _apply({"op":"set_size","beat":2,"size":72})   # ingredientMacros
    assert ap == [] and rej
    _, ap, _ = _apply({"op":"set_size","beat":0,"size":72})     # footageCaption
    assert ap
def test_bump_yoff_requires_bottle():
    _, ap, rej = _apply({"op":"bump_yoff","beat":1,"delta":50}) # painList: no bottle
    assert ap == [] and rej
    _, ap, _ = _apply({"op":"bump_yoff","beat":3,"delta":50})   # valueCards: bottle
    assert ap
def test_edit_copy_field_type_guard():
    _, ap, _ = _apply({"op":"edit_copy","beat":4,"field":"stickerText","text":"HÀNG EU"})  # trust has it
    assert ap
    _, ap, rej = _apply({"op":"edit_copy","beat":2,"field":"stickerText","text":"X"})       # ingredientMacros
    assert ap == [] and rej
def test_edit_copy_compliance_autorevert():
    d, ap, rej = _apply({"op":"edit_copy","beat":4,"field":"stickerText","text":"ĐẶC TRỊ MỤN"})
    assert ap == [] and rej and d["beats"][4]["stickerText"] == "XUẤT XỨ EU"   # reverted
def test_set_bottleh_clamped():
    d, ap, _ = _apply({"op":"set_bottleH","beat":3,"bottleH":99999})
    assert d["beats"][3]["bottleH"] == 1100
def test_reorder_permutation_only():
    _, ap, _ = apply_edits(_data(), [{"op":"reorder","order":[5,4,3,2,1,0]}]); assert ap
    _, ap, rej = apply_edits(_data(), [{"op":"reorder","order":[0,0]}]); assert ap == [] and rej
def test_unknown_op_dropped():
    _, ap, rej = _apply({"op":"nuke","beat":0}); assert ap == [] and rej
def test_editable_ops_lists_only_valid():
    d = _data()
    assert "set_size" in editable_ops(d["beats"][0])            # footageCaption
    assert "set_size" not in editable_ops(d["beats"][2])        # ingredientMacros
```

## Task 5 — `pixelle/tests/test_auto_patch.py`  (4 min)  [target: services/auto_patch.apply_render_fixes]
Test functions:
- `test_vo_overrun_extends_dur`: beat dur 200, finding `{kind:vo_overrun,beat:0,min_dur:300}` → dur 306 (min_dur+pad).
- `test_badges_overflow_trims`: 5 badges, finding keep 3 → 3.
- `test_sticker_overlap_bumps_yoff`: yoff_delta 100 → bottleYoff += 100.
- `test_bottle_tiny_raises_bottleH`: set_bottleH 500 on bottleH 300 → 500.
- `test_headline_overflow_shrinks`: size 80 → 62.
- `test_asset_missing_is_residual`: `{kind:asset_missing}` → in residual, applied empty.
- `test_input_not_mutated`: original dict unchanged after call (deepcopy proof).

## Task 6 — `pixelle/tests/test_qa_rules.py`  (4 min)  [target: services/qa.check_render_rules]
Use `public_dir=str(tmp_path)` (empty) so asset checks fire deterministically:
- `test_asset_missing_hard`: beat src `"nope.mp4"` → finding kind asset_missing, hard True, `hard_count>=1`.
- `test_badges_overflow_hard`: 4 badges → finding badges_overflow hard True.
- `test_headline_overflow_soft`: 25-char headline at size 80 → finding headline_overflow hard False.
- `test_returns_shape`: result has keys `ok,warnings,findings,hard_count,info`.

## Task 7 — `verify.ps1` (studio root)  (3 min)  = the DONE gate
```powershell
param([switch]$NoRender)
$ErrorActionPreference='Stop'; $root=$PSScriptRoot; $fail=0
Write-Host "[1/3] pytest" -ForegroundColor Cyan
& "$root\pixelle\.venv\Scripts\python" -m pytest "$root\pixelle\tests" -q; if($LASTEXITCODE){$fail=1}
Write-Host "[2/3] qa self-test" -ForegroundColor Cyan
& "$root\pixelle\.venv\Scripts\python" -m pixelle_video.services.qa; if($LASTEXITCODE){$fail=1}
if(-not $NoRender){
  Write-Host "[3/3] smoke render (frame 0)" -ForegroundColor Cyan
  Push-Location "$root\openmontage\remotion-composer"
  npx remotion still src/index.tsx NativeReel out/_verify_smoke.png --props=..\..\pixelle\aloe_brain_authored.json --frame=0 --log=error
  if($LASTEXITCODE){$fail=1}; Pop-Location
} else { Write-Host "[3/3] smoke render SKIPPED (-NoRender)" -ForegroundColor Yellow }
if($fail){Write-Host "VERIFY: FAIL" -ForegroundColor Red; exit 1} else {Write-Host "VERIFY: GREEN" -ForegroundColor Green}
```

## Task 8 — red-green proof + subagent review + gate  (harness)
1. Run `verify.ps1 -NoRender` → all tests GREEN (evidence pasted).
2. **Red-green proof** (per module): temporarily break one line of each target (e.g. comment the beat-type guard in editor_edits), run pytest, confirm the matching test FAILS, restore. Record which test caught it.
3. **Subagent review** (requesting-code-review): dispatch a reviewer subagent over `pixelle/tests/` with the TDD anti-patterns doc — flag mocks/coupling/test-only methods. Fix Critical/Important.
4. Full `verify.ps1` (with smoke render) GREEN → Phase 1 done.

---

## Execution method (superpowers, max harness)
Tasks 1–6 are independent files with no shared state → **dispatch as PARALLEL test-writer subagents**
(dispatching-parallel-agents), each given: the target module path + the test spec above + "no mocks, real
imports, prove red-green". Then Task 8 reviewer subagent. Controller (me) integrates + runs `verify.ps1`
+ reports with pasted evidence (verification-before-completion).

## Self-review (writing-plans gate)
- Spec coverage: all 6 units in the design are covered (paths, compliance, normalize, editor_edits, auto_patch, qa) ✅
- Placeholder scan: no TBD/TODO; exemplar files have complete code; spec-only tasks list exact fn names + assertions ✅
- Type/behavior grounded: assertions match the ACTUAL code read from the modules (compliance patterns, apply_edits guard, auto_patch kinds, normalize coercions) ✅
- Risk: characterization tests could lock a current bug → Task 8 reviewer + compliance eyeball mitigates ✅
