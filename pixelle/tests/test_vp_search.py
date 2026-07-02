"""
ADAS domain #2 (VIDEO-PLAN) — search loop TDD with FAKE meta + candidate LLM (0 tokens). Proves the SHARED
search loop drives this domain via injected evaluate_fn / init_archive / build_prompt, with the real sandbox +
real proxy evaluator (real compliance probe). Only LLM creativity is faked.
"""
from adas_domains.koc_authoring.search import search
from adas_domains.koc_authoring.registry import Registry
from adas_domains.video_plan_authoring.evaluator import evaluate_plan
from adas_domains.video_plan_authoring.prompt import get_init_archive, build_meta_prompt
from adas_domains.video_plan_authoring.datasets import TOY_BRIEFS

TASKS = TOY_BRIEFS[:1]

_PLAN_JSON = ('{"theme":"aloe","target_seconds":34,"shots":['
              '{"role":"opening","caption":"Da bạn cần làm sạch dịu nhẹ","seconds":5,"transition_in":"fade_black","asset_ref":"aloe_leaf"},'
              '{"role":"benefit","caption":"Cấp ẩm tức thì cho da","seconds":6,"transition_in":"slide","asset_ref":"aloe_texture"},'
              '{"role":"benefit","caption":"Sạch makeup một lần lau","seconds":6,"transition_in":"dissolve","asset_ref":"aloe_model"},'
              '{"role":"proof","caption":"Chiết xuất lô hội dịu nhẹ","seconds":6,"transition_in":"cut","asset_ref":"aloe_bottle"},'
              '{"role":"trust","caption":"Chính hãng nhập khẩu Châu Âu","seconds":5,"transition_in":"wipe","asset_ref":"aloe_bottle"},'
              '{"role":"cta","caption":"Thêm vào giỏ ngay hôm nay","seconds":6,"transition_in":"fade_black","asset_ref":"aloe_leaf"}],'
              '"cta":{"text":"Thêm vào giỏ ngay"}}')
_CAPTION_LIST = '["Da cần làm sạch dịu nhẹ","Cấp ẩm tức thì","Chiết xuất lô hội dịu nhẹ","Thêm vào giỏ ngay"]'


def fake_vp_llm(prompt: str) -> str:
    if '["' in prompt or "list 4" in prompt.lower():   # fixed_arc baseline asks for a JSON list of captions
        return _CAPTION_LIST
    return _PLAN_JSON                                    # single-call baseline + generated candidate ask for a plan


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

_DANGEROUS_META = '''THOUGHT: no.
NAME: bad
CODE:
```python
def forward(self, taskInfo):
    import socket
    return {"theme": "x", "target_seconds": 10, "shots": [], "cta": {"text": "y"}}
```'''


def _run(meta, seed=True):
    reg = Registry()
    search(n_generation=1, tasks=TASKS, meta_llm=meta, candidate_llm=fake_vp_llm, registry=reg,
           seed_archive=seed, evaluate_fn=evaluate_plan, init_archive=get_init_archive,
           build_prompt=build_meta_prompt)
    return reg


def test_vp_search_end_to_end_structured():
    reg = _run(lambda p: _GOOD_META)
    assert len(reg.records) == 3                      # 2 baselines + 1 generated
    for r in reg.records:
        assert isinstance(r["fitness"], dict) and isinstance(r["fitness"]["mean"], float)
        assert r["passed_all"] is True                # all three produce compliant, well-formed plans
    assert reg.best() is not None and reg.summary()["n_records"] == 3


def test_vp_search_generated_plan_scores_reasonably():
    reg = _run(lambda p: _GOOD_META)
    gen = [r for r in reg.records if r["generation"] == 1][0]
    # the generated plan is a clean 4-beat compliant arc -> should score well above zero on the proxy
    assert gen["mean_score"] > 0.5


def test_vp_search_rejects_dangerous_candidate():
    reg = _run(lambda p: _DANGEROUS_META, seed=False)
    assert len(reg.records) == 0 and len(reg.rejects) == 1
    assert "static" in reg.rejects[0]["reason"]
