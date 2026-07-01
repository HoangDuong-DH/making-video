"""
ADAS #3 (safe self-evolve) — evolve_from_store: run the SHARED meta-search over REAL shipped briefs pulled from
the eval_store, with the VIDEO-PLAN domain injected. 0 tokens (FAKE meta + candidate LLMs). Empty store must be a
no-op (registry unchanged, no crash). Offline; no pixelle_video import (isolation).
"""
import inspect
import re

from adas_domains.koc_authoring.registry import Registry
from adas_domains.video_plan_authoring import evolve as evolve_mod
from adas_domains.video_plan_authoring.eval_store import record_outcome
from adas_domains.video_plan_authoring.evolve import evolve_from_store

# a REAL-shaped shipped brief (mirrors TOY_BRIEFS / test_eval_store), enough facts to author offline
BRIEF = {"product": "Nước tẩy trang Eveline Aloe + Collagen 500ml",
         "benefits": ["làm sạch dịu nhẹ", "cấp ẩm"], "tone": "thân thiện, đáng tin",
         "assets": ["aloe_bottle", "aloe_leaf", "aloe_texture", "aloe_model"],
         "target_seconds": 34.0, "cta_goal": "thêm giỏ"}
BRIEF2 = {"product": "Serum Vitamin C Beauty Visage",
          "benefits": ["làm sáng da", "mờ thâm"], "tone": "trẻ trung",
          "assets": ["serum_drop", "serum_bottle", "serum_skin"],
          "target_seconds": 32.0, "cta_goal": "đặt mua"}

# canned plan JSON the sandboxed candidate returns when asked for a full plan (a clean, compliant 4-beat arc)
_PLAN_JSON = ('{"theme":"aloe","target_seconds":20,"shots":['
             '{"role":"opening","caption":"Da bạn cần làm sạch dịu nhẹ","seconds":4,"transition_in":"fade_black","asset_ref":"aloe_leaf"},'
             '{"role":"benefit","caption":"Cấp ẩm tức thì cho da","seconds":6,"transition_in":"dissolve","asset_ref":"aloe_texture"},'
             '{"role":"proof","caption":"Chiết xuất lô hội dịu nhẹ","seconds":5,"transition_in":"cut","asset_ref":"aloe_bottle"},'
             '{"role":"cta","caption":"Thêm vào giỏ ngay hôm nay","seconds":5,"transition_in":"fade_black","asset_ref":"aloe_bottle"}],'
             '"cta":{"text":"Thêm vào giỏ ngay"}}')
_CAPTION_LIST = '["Da cần làm sạch dịu nhẹ","Cấp ẩm tức thì","Chiết xuất lô hội dịu nhẹ","Thêm vào giỏ ngay"]'


def fake_vp_candidate_llm(prompt: str) -> str:
    # the fixed_arc baseline asks for a JSON list of captions; everything else asks for a whole plan
    if '["' in prompt or "list 4" in prompt.lower():
        return _CAPTION_LIST
    return _PLAN_JSON


# a valid, safe generated candidate in the exact fenced-block meta format (same shape as test_vp_search)
_GOOD_META = '''THOUGHT: Ask the LLM for a full plan then trust it; robust fallback keeps a valid arc.
NAME: llm_full_plan
CODE:
```python
def forward(self, taskInfo):
    import json
    raw = self.llm('Lap ke hoach video JSON {"theme","target_seconds","shots","cta"} cho ' + str(taskInfo.get("product", "")))
    try:
        return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except Exception:
        t = float(taskInfo.get("target_seconds", 20) or 20)
        return {"theme": "x", "target_seconds": t, "cta": {"text": "Mua ngay"}, "shots": [
            {"role": "opening", "caption": "Lam sach diu nhe", "seconds": 5, "transition_in": "fade_black", "asset_ref": ""},
            {"role": "benefit", "caption": "Cap am tuc thi", "seconds": 5, "transition_in": "dissolve", "asset_ref": ""},
            {"role": "cta", "caption": "Them vao gio", "seconds": 5, "transition_in": "fade_black", "asset_ref": ""}]}
```'''


def test_evolve_from_store_runs_over_real_briefs(tmp_path):
    """One recorded shipped brief -> search seeds 2 baselines + generates 1 candidate over the REAL brief."""
    store = str(tmp_path / "eval.jsonl")
    record_outcome(store, product="Aloe v3", brief=BRIEF, human_rating=4,
                   human_notes="template AI-slop", taste_issues=["template"], ts="2026-07-01")
    reg = Registry()
    out = evolve_from_store(store, meta_llm=lambda p: _GOOD_META, candidate_llm=fake_vp_candidate_llm,
                            registry=reg, n_generation=1)
    assert out is reg                                   # returns the (same) registry object
    assert len(reg.records) == 3                        # 2 baselines + 1 generated
    names = {r["name"] for r in reg.records}
    assert "single_call_json_plan" in names and "fixed_arc_llm_captions" in names  # VIDEO-PLAN seed archive
    assert any(r["generation"] == 1 for r in reg.records)                          # a generated candidate exists
    for r in reg.records:                               # STRUCTURED fitness (never a string)
        assert isinstance(r["fitness"], dict) and isinstance(r["fitness"]["mean"], float)


def test_evolve_from_store_two_briefs_evaluates_on_both(tmp_path):
    store = str(tmp_path / "eval.jsonl")
    record_outcome(store, product="Aloe", brief=BRIEF, human_rating=4)
    record_outcome(store, product="Serum", brief=BRIEF2, human_rating=8)
    reg = Registry()
    evolve_from_store(store, meta_llm=lambda p: _GOOD_META, candidate_llm=fake_vp_candidate_llm,
                      registry=reg, n_generation=1)
    assert len(reg.records) == 3                        # baselines + generated, each scored over BOTH real briefs
    for r in reg.records:
        assert r["n_tasks"] == 2


def test_evolve_from_store_min_rating_filters_low_rated(tmp_path):
    """min_rating keeps only briefs whose outcome rated >= threshold (learn from the GOOD shipped work)."""
    store = str(tmp_path / "eval.jsonl")
    record_outcome(store, product="lo", brief=BRIEF, human_rating=4)     # below threshold -> excluded
    record_outcome(store, product="hi", brief=BRIEF2, human_rating=9)    # kept
    reg = Registry()
    evolve_from_store(store, meta_llm=lambda p: _GOOD_META, candidate_llm=fake_vp_candidate_llm,
                      registry=reg, n_generation=1, min_rating=7.0)
    assert reg.records and all(r["n_tasks"] == 1 for r in reg.records)   # only the one high-rated brief survived


def test_evolve_from_empty_store_is_noop(tmp_path):
    """No outcomes -> registry unchanged, no search, NO crash (logged note instead)."""
    store = str(tmp_path / "nope.jsonl")                # does not exist
    reg = Registry()
    notes = []
    out = evolve_from_store(store, meta_llm=lambda p: _GOOD_META, candidate_llm=fake_vp_candidate_llm,
                            registry=reg, n_generation=1, log=notes.append)
    assert out is reg
    assert reg.records == [] and reg.rejects == []      # untouched
    assert any("no" in n.lower() and "task" in n.lower() for n in notes)  # logged a note, did not crash


def test_evolve_from_store_min_rating_filters_everything_is_noop(tmp_path):
    """A store with only low-rated outcomes under a high min_rating -> no tasks -> no-op, no crash."""
    store = str(tmp_path / "eval.jsonl")
    record_outcome(store, product="lo", brief=BRIEF, human_rating=4)
    reg = Registry()
    out = evolve_from_store(store, meta_llm=lambda p: _GOOD_META, candidate_llm=fake_vp_candidate_llm,
                            registry=reg, n_generation=1, min_rating=9.0)
    assert out is reg and reg.records == []


def test_isolation_no_pixelle_video_import():
    # the invariant is "no IMPORT of pixelle_video" — a docstring mention is fine (IMPORTS only)
    assert not re.search(r"^\s*(from|import)\s+pixelle_video", inspect.getsource(evolve_mod), re.M)
