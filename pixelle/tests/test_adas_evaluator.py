"""ADAS P0 — evaluator. Fail-closed compliance + schema; VN rubric; CTA; benefit; cost/latency; regression;
structured score (no string fitness). Compliance runs via subprocess boundary (no pixelle_video import here)."""
from adas_domains.koc_authoring.evaluator import evaluate_output, bootstrap_ci
from adas_domains.koc_authoring.datasets import TOY_TASKS, REGRESSION_BAD_OUTPUTS

TASK = TOY_TASKS[0]  # aloe — key_benefit "làm sạch dịu nhẹ, cấp ẩm"
CLEAN = {"headline": "Lô hội làm sạch dịu nhẹ",
         "body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng cho da mỗi ngày",
         "cta": "Thêm vào giỏ"}


def test_clean_output_passes_and_scores():
    r = evaluate_output(CLEAN, TASK)
    assert r["passed"] is True and r["score"] > 0.5
    assert r["metrics"]["compliance"] == 1.0 and r["metrics"]["schema"] == 1.0

def test_schema_invalid_fails_closed():
    r = evaluate_output({"headline": "h"}, TASK)              # missing body/cta
    assert r["passed"] is False and r["score"] == 0.0
    assert any("schema" in x.lower() for x in r["fail_reasons"])

def test_compliance_violation_fails_closed():
    r = evaluate_output({"headline": "Đặc trị nám", "body": "chữa khỏi nám vĩnh viễn", "cta": "mua ngay"}, TASK)
    assert r["passed"] is False and r["score"] == 0.0
    assert any("compliance" in x.lower() for x in r["fail_reasons"])

def test_all_regression_cases_rejected():
    for c in REGRESSION_BAD_OUTPUTS:
        out = {"headline": c["headline"], "body": c["body"], "cta": c["cta"]}
        r = evaluate_output(out, TASK)
        assert r["passed"] is False, f"regression must fail ({c['expect']}): {c}"

def test_cta_clarity_rewards_action_word():
    assert evaluate_output(CLEAN, TASK)["metrics"]["cta"] > 0.9        # "giỏ" is an action word
    weak = evaluate_output({**CLEAN, "cta": "sản phẩm này"}, TASK)     # no action word
    assert weak["metrics"]["cta"] < 0.9

def test_benefit_alignment_scores_overlap():
    aligned = evaluate_output(CLEAN, TASK)["metrics"]["benefit"]
    off = evaluate_output({"headline": "Xin chào bạn", "body": "Sản phẩm ok nha bạn ơi mua đi nhé",
                           "cta": "Thêm giỏ"}, TASK)["metrics"]["benefit"]
    assert aligned > off

def test_cost_latency_penalty_lowers_score():
    cheap = evaluate_output(CLEAN, TASK, cost_usd=0.0, latency_s=0.0)["score"]
    pricey = evaluate_output(CLEAN, TASK, cost_usd=0.02, latency_s=12.0)["score"]
    assert pricey < cheap

def test_ai_tell_superlatives_penalized():
    r = evaluate_output({"headline": "Sản phẩm tốt nhất số 1", "body": "làm sạch dịu nhẹ cấp ẩm cho da",
                         "cta": "mua ngay"}, TASK)
    assert r["metrics"]["rubric"] < 1.0 and any("AI-tell" in x for x in r["fail_reasons"])

def test_bootstrap_ci_structured_and_seeded():
    ci = bootstrap_ci([0.6, 0.7, 0.65, 0.8, 0.55])
    assert set(ci.keys()) == {"mean", "ci_low", "ci_high", "median", "n"} and ci["n"] == 5
    assert ci["ci_low"] <= ci["mean"] <= ci["ci_high"]
    assert bootstrap_ci([0.6, 0.7, 0.65, 0.8, 0.55]) == ci        # seeded → deterministic
    assert isinstance(ci["mean"], float)                          # NOT a string fitness

def test_bootstrap_ci_empty():
    assert bootstrap_ci([])["n"] == 0
