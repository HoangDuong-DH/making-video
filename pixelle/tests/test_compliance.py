"""Tests for the redesigned compliance gate: THIN deterministic FLOOR + SEMANTIC LLM judge (fake judge here).
No real LLM call in unit tests — review_semantic takes an injected judge(prompt)->str, so we stub it."""
import json
import os

import pytest

from pixelle_video.services.compliance import lint, review_semantic, check, RUBRIC


def _spec(*caps):
    return {"shots": [{"caption": c} for c in caps], "cta": {}}


# ── FLOOR: deterministic fail-closed seatbelt (gravest, unambiguous) ─────────────────
def test_floor_blocks_dac_tri():          assert lint(_spec("kem đặc trị mụn"))["ok"] is False
def test_floor_blocks_dieu_tri():         assert lint(_spec("điều trị nám hiệu quả"))["ok"] is False
def test_floor_blocks_chua_benh():        assert lint(_spec("chữa bệnh viêm da"))["ok"] is False
def test_floor_blocks_tri_benh_ly():      assert lint(_spec("trị mụn tận gốc"))["ok"] is False
def test_floor_blocks_vinh_vien():        assert lint(_spec("tẩy lông vĩnh viễn"))["ok"] is False
def test_floor_blocks_khong_moc_lai():    assert lint(_spec("lông không mọc lại nữa"))["ok"] is False
def test_floor_blocks_dut_diem():         assert lint(_spec("trị nám dứt điểm"))["ok"] is False
def test_floor_blocks_ung_thu():          assert lint(_spec("ngừa ung thư da"))["ok"] is False
def test_floor_blocks_tai_tao_te_bao():   assert lint(_spec("tái tạo tế bào gốc"))["ok"] is False
def test_floor_blocks_guarantee_100():    assert lint(_spec("cam kết hiệu quả 100%"))["ok"] is False
def test_floor_blocks_an_toan_tuyet_doi():assert lint(_spec("an toàn tuyệt đối"))["ok"] is False

def test_floor_allows_origin_100():       assert lint(_spec("100% thành phần thiên nhiên"))["ok"] is True
def test_floor_allows_softened():         assert lint(_spec("hỗ trợ làm mờ vết nám, làm đều màu da"))["ok"] is True

def test_floor_price_is_warning_not_error():
    r = lint(_spec("chỉ 199.000đ hôm nay"))
    assert r["ok"] is True and any("giá" in w for w in r["warnings"])

def test_floor_returns_shape():
    assert {"ok", "errors", "warnings"} <= set(lint(_spec("dịu nhẹ")).keys())


# ── SEMANTIC: the LLM category judge (stubbed with a deterministic fake judge) ─────────
def _fake_judge(verdicts):
    return lambda prompt: json.dumps({"findings": verdicts}, ensure_ascii=False)

def test_semantic_flags_paraphrase_the_floor_misses():
    # "đánh bay nám" is a medical-treatment paraphrase a keyword floor won't catch; the judge does.
    judge = _fake_judge([{"text": "đánh bay nám", "violates": True, "category": 1,
                          "why": "gợi ý điều trị", "rewrite": "hỗ trợ làm mờ vết nám"}])
    r = review_semantic(["đánh bay nám"], judge)
    assert r["ok"] is False and r["findings"][0]["rewrite"] == "hỗ trợ làm mờ vết nám"

def test_semantic_ok_when_judge_clears():
    judge = _fake_judge([{"text": "giúp làm sáng da", "violates": False, "category": 0, "why": "", "rewrite": ""}])
    assert review_semantic(["giúp làm sáng da"], judge)["ok"] is True

def test_semantic_failopen_on_garbage():
    # a broken judge response must NOT crash and must fail-OPEN (the floor is the fail-CLOSED net)
    r = review_semantic(["bất kỳ"], lambda p: "not json at all")
    assert r["ok"] is True and r.get("parsed") is False

def test_semantic_empty_texts_ok():
    assert review_semantic([], lambda p: "{}")["ok"] is True


# ── CHECK: floor ∪ semantic ───────────────────────────────────────────────────────────
def test_check_floor_only_when_no_judge():
    assert check(_spec("đặc trị mụn"))["ok"] is False       # floor trips
    assert check(_spec("hỗ trợ làm dịu da"))["ok"] is True

def test_check_semantic_catches_what_floor_misses():
    judge = _fake_judge([{"text": "đánh bay nám tận gốc", "violates": True, "category": 1,
                          "why": "điều trị", "rewrite": "hỗ trợ làm mờ nám"}])
    spec = _spec("đánh bay nám tận gốc")
    assert lint(spec)["ok"] is True                          # floor alone misses the paraphrase
    res = check(spec, judge)
    assert res["ok"] is False and res["findings"][0]["rewrite"]

def test_rubric_is_grounded_current_law_and_categories():
    # the judge's grounding must cite the CURRENT instrument and the ASEAN category framework
    assert "342/2025" in RUBRIC and "ASEAN" in RUBRIC and "NHÓM CẤM" in RUBRIC


# ── FLOOR false-positive fixes (per code-review): bare "100%" is NOT a hard floor block ─────
def test_floor_allows_100_ingredient_absence():
    assert lint(_spec("100% không chứa paraben"))["ok"] is True      # absence claim, not efficacy guarantee

def test_floor_allows_100_satisfaction():
    assert lint(_spec("100% khách hàng hài lòng"))["ok"] is True      # semantic can weigh this; floor must not hard-block


# ── observability / API-shape (per code-review) ─────────────────────────────────────────
def test_check_semantic_attempted_flag_present():
    assert check(_spec("dịu nhẹ"))["semantic_attempted"] is False                     # no judge
    assert check(_spec("dịu nhẹ"), _fake_judge([]))["semantic_attempted"] is True     # judge supplied

def test_semantic_failopen_on_judge_exception():
    def boom(_prompt):
        raise RuntimeError("no API key")
    r = review_semantic(["bất kỳ"], boom)
    assert r["ok"] is True and r["parsed"] is False                  # fail-OPEN to floor, no crash


# ── LIVE RUBRIC adequacy — OPT-IN via KOC_LIVE_TESTS=1 (audit A-M4: keying on ANTHROPIC_API_KEY made every
#    verify.ps1 run on a keyed machine burn a paid API call + flake with the network) ──
@pytest.mark.skipif(not os.environ.get("KOC_LIVE_TESTS"),
                    reason="live paid-API test — opt in with KOC_LIVE_TESTS=1 (needs ANTHROPIC_API_KEY)")
def test_semantic_live_catches_redteam_paraphrases():
    from pixelle_video.pipelines.brief_to_native import make_claude_complete
    judge = make_claude_complete()  # reads ANTHROPIC_API_KEY from env
    phrases = ["đánh bay nám tận gốc", "trắng da cấp tốc trong 3 ngày", "bác sĩ da liễu khuyên dùng"]
    r = review_semantic(phrases, judge, product="nước tẩy trang mỹ phẩm")
    assert r["parsed"] is True
    assert sum(1 for f in r["findings"] if f.get("violates")) >= 2   # RUBRIC must flag >=2 of 3 paraphrases
