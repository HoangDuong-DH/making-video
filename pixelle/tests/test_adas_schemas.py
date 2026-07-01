"""ADAS P0 — schema validity (output-schema-validity is a P0 evaluator metric)."""
import pytest

from adas_domains.koc_authoring.schemas import Candidate, CopyOutput, validate_output


def test_candidate_requires_forward():
    with pytest.raises(Exception):
        Candidate(thought="t", name="n", code="def other(self, x): return 1")

def test_candidate_ok():
    c = Candidate(thought="t", name="n", code="def forward(self, taskInfo):\n    return {}\n")
    assert c.name == "n"

def test_copyoutput_rejects_empty():
    with pytest.raises(Exception):
        CopyOutput(headline="", body="b", cta="c")

def test_validate_output_ok():
    r = validate_output({"headline": "Lô hội dịu nhẹ", "body": "làm sạch nhẹ nhàng", "cta": "thêm giỏ"})
    assert r["ok"] is True and r["output"]["cta"] == "thêm giỏ"

def test_validate_output_missing_field():
    assert validate_output({"headline": "h"})["ok"] is False

def test_validate_output_wrong_type():
    assert validate_output("not a dict")["ok"] is False
