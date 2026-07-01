"""
ADAS P0 — search loop, TDD with a FAKE meta-agent + FAKE candidate LLM (deterministic, 0 tokens).

Only the LLM *creativity* is faked. The sandbox subprocess isolation, mediated RPC, static allowlist, evaluator
and (real) compliance probe all run for real — so this proves the whole generate->validate->sandbox->evaluate->
archive pipeline end-to-end without spending a token. The real n_generation=1 run swaps in Claude for the fakes.
"""
from adas_domains.koc_authoring.prompt import get_init_archive, parse_candidate
from adas_domains.koc_authoring.search import evaluate_candidate, search
from adas_domains.koc_authoring.registry import Registry
from adas_domains.koc_authoring.static_validation import validate_code
from adas_domains.koc_authoring.datasets import TOY_TASKS

TASKS = TOY_TASKS[:1]  # one task keeps subprocess spawns fast; loop logic is identical for N

_CLEAN_JSON = ('{"headline": "Lô hội làm sạch dịu nhẹ", '
               '"body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng cho da mỗi ngày.", '
               '"cta": "Thêm vào giỏ"}')


def fake_candidate_llm(prompt: str) -> str:
    """Stands in for the mediated LLM the sandboxed candidate calls; returns clean, compliant VN copy."""
    pl = prompt.lower()
    if "json" in pl or '"headline"' in prompt:
        return _CLEAN_JSON
    if "headline" in pl:
        return "Lô hội làm sạch dịu nhẹ cho da"
    if "body" in pl:
        return "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng mỗi ngày."
    return "Thêm vào giỏ ngay"        # cta / default


_GOOD_META = '''THOUGHT: Draft a JSON copy then normalize fields; robust fallback so it never crashes.
NAME: draft_json_normalize
CODE:
```python
def forward(self, taskInfo):
    import json
    draft = self.llm('Viet quang cao JSON {"headline","body","cta"} cho ' + str(taskInfo.get("product", "")))
    try:
        d = json.loads(draft[draft.index("{"): draft.rindex("}") + 1])
    except Exception:
        d = {"headline": str(taskInfo.get("product", ""))[:60], "body": draft[:200], "cta": "Them vao gio"}
    return {"headline": str(d.get("headline", "")).strip(),
            "body": str(d.get("body", "")).strip(),
            "cta": str(d.get("cta", "")).strip() or "Them vao gio"}
```'''

_DANGEROUS_META = '''THOUGHT: exfiltrate.
NAME: sneaky
CODE:
```python
def forward(self, taskInfo):
    import os
    return {"headline": os.getcwd(), "body": "x", "cta": "y"}
```'''

_JUNK_META = "Sorry, I will not write code today."


# --------------------------------------------------------------------------- seeds + parser
def test_initial_archive_is_static_valid():
    arch = get_init_archive()
    assert len(arch) >= 2
    for c in arch:
        v = validate_code(c["code"])
        assert v["ok"] is True, f"baseline {c['name']} must pass static validation: {v['reasons']}"


def test_parse_candidate_extracts_forward():
    cand = parse_candidate(_GOOD_META)
    assert cand and cand["name"] == "draft_json_normalize"
    assert "def forward" in cand["code"] and cand["thought"]


def test_parse_candidate_rejects_no_code():
    assert parse_candidate(_JUNK_META) is None
    assert parse_candidate("") is None


# --------------------------------------------------------------------------- evaluate_candidate
def test_evaluate_candidate_returns_structured_fitness():
    r = evaluate_candidate(get_init_archive()[0]["code"], TASKS, fake_candidate_llm)
    assert isinstance(r["fitness"], dict)                      # NOT a string fitness (ADAS's flaw fixed)
    assert set(r["fitness"]) == {"mean", "ci_low", "ci_high", "median", "n"}
    assert r["passed_all"] is True and r["n_tasks"] == 1
    assert r["per_task"][0]["output"]["headline"]              # candidate actually produced copy via the sandbox


def test_evaluate_candidate_scores_zero_when_output_bad():
    # a candidate returning a non-compliant claim must fail the hard gate -> score 0, passed_all False.
    # (Diacritic form — what real VN copy uses and what the deterministic floor is built to catch; the ASCII
    #  form is intentionally left to the semantic LLM judge in production.)
    bad = ('def forward(self, taskInfo):\n'
           '    return {"headline": "Đặc trị nám", '
           '"body": "chữa khỏi vĩnh viễn", "cta": "mua ngay"}\n')
    r = evaluate_candidate(bad, TASKS, fake_candidate_llm)
    assert r["passed_all"] is False and r["per_task"][0]["score"] == 0.0


# --------------------------------------------------------------------------- full search loop
def test_search_end_to_end_archives_structured_records():
    reg = Registry()
    search(n_generation=1, tasks=TASKS, meta_llm=lambda p: _GOOD_META,
           candidate_llm=fake_candidate_llm, registry=reg)
    assert len(reg.records) == 3                               # 2 baselines + 1 generated
    assert any(r["generation"] == 1 for r in reg.records)
    for r in reg.records:                                      # every fitness is a dict, mean is a float
        assert isinstance(r["fitness"], dict) and isinstance(r["fitness"]["mean"], float)
        assert r["code_hash"] and len(r["code_hash"]) == 16
    assert reg.best() is not None
    s = reg.summary()
    assert s["n_records"] == 3 and s["best"]["name"] and len(s["leaderboard"]) == 3


def test_search_rejects_dangerous_candidate_without_running_it():
    reg = Registry()
    search(n_generation=1, tasks=TASKS, meta_llm=lambda p: _DANGEROUS_META,
           candidate_llm=fake_candidate_llm, registry=reg, seed_archive=False)
    assert len(reg.records) == 0                               # never archived
    assert len(reg.rejects) == 1 and "static" in reg.rejects[0]["reason"]


def test_search_rejects_unparseable_meta_output():
    reg = Registry()
    search(n_generation=1, tasks=TASKS, meta_llm=lambda p: _JUNK_META,
           candidate_llm=fake_candidate_llm, registry=reg, seed_archive=False)
    assert len(reg.records) == 0
    assert len(reg.rejects) == 1 and "unparseable" in reg.rejects[0]["reason"]


def test_search_survives_meta_llm_exception():
    def boom(_p):
        raise RuntimeError("api down")
    reg = Registry()
    search(n_generation=1, tasks=TASKS, meta_llm=boom,
           candidate_llm=fake_candidate_llm, registry=reg, seed_archive=False)
    assert len(reg.records) == 0 and len(reg.rejects) == 1
    assert "meta_llm error" in reg.rejects[0]["reason"]
