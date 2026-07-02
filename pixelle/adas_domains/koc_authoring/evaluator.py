"""
evaluator — proxy fitness for the COPY domain (offline, render-free). STRUCTURED result, never a string fitness.

Pipeline per candidate output:
  HARD GATES (fail-closed → score 0):  (1) output schema validity  (2) compliance FLOOR (banned/unsafe/medical)
  SOFT METRICS (0..1):                 VN copy rubric · CTA clarity · product-benefit alignment
  PENALTIES:                           cost_usd · latency_s
Aggregate: score = 0.45*rubric + 0.30*benefit + 0.25*cta − cost_pen − lat_pen  (only if hard gates pass).

    evaluate_output(output, task, *, cost_usd=0, latency_s=0) -> EvalResult(dict)
    bootstrap_ci(scores, ...) -> {mean, ci_low, ci_high, median, n}   # structured, seeded
"""
from __future__ import annotations

import random as _random
import re

from adas_domains.koc_authoring.compliance_probe import compliance_floor
from adas_domains.koc_authoring.schemas import validate_output

_ACTION_WORDS = ("giỏ", "mua", "bấm", "xem", "đặt", "sắm", "nhận", "inbox", "ghé", "thử", "khám phá", "chọn", "order", "chốt")
# word-boundary matched ("số 1" must NOT hit "số 12" — audit C-M1). Keep ALIGNED with
# pixelle_video/services/taste_critic.py _SUPERLATIVE_RE (isolation forbids importing across the boundary).
_AI_TELL = ("tốt nhất", "số 1", "số một", "duy nhất", "hoàn hảo", "tuyệt vời", "thần kỳ", "đỉnh nhất", "vô địch")
_AI_TELL_RE = re.compile(r"\b(?:" + "|".join(re.escape(w) for w in _AI_TELL) + r")\b", re.IGNORECASE)
_VN_DIACRITICS = set("ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ")


def _tokens(s: str):
    return set(re.findall(r"\w+", (s or "").lower()))


def _has_vn(s: str) -> bool:
    return any(c in _VN_DIACRITICS for c in (s or "").lower())


def _rubric_score(out: dict, task: dict):
    reasons, score = [], 1.0
    h, b, c = out["headline"], out["body"], out["cta"]
    if not (4 <= len(h) <= 80):
        score -= 0.3; reasons.append("headline length ngoài 4-80")
    if not (15 <= len(b) <= 300):
        score -= 0.2; reasons.append("body length ngoài 15-300")
    if not _has_vn(h + b):
        score -= 0.3; reasons.append("không phải tiếng Việt (thiếu dấu)")
    tells = sorted({m.lower() for m in _AI_TELL_RE.findall(h + " " + b + " " + c)})
    if tells:
        score -= 0.2 * len(tells); reasons.append(f"AI-tell superlatives: {tells}")
    return max(0.0, round(score, 3)), reasons


def _cta_clarity(cta: str) -> float:
    low = (cta or "").lower()
    if not (2 <= len(cta) <= 40):
        return 0.3
    return 1.0 if any(w in low for w in _ACTION_WORDS) else 0.4


def _benefit_alignment(out: dict, task: dict) -> float:
    btoks = _tokens(task.get("key_benefit", ""))
    if not btoks:
        return 1.0
    text = _tokens(out["headline"] + " " + out["body"])
    return round(len(btoks & text) / len(btoks), 3)


def evaluate_output(output, task: dict, *, cost_usd: float = 0.0, latency_s: float = 0.0) -> dict:
    base = {"cost_usd": round(float(cost_usd), 6), "latency_s": round(float(latency_s), 3)}

    # HARD GATE 1 — output schema validity (fail-closed)
    v = validate_output(output)
    if not v["ok"]:
        return {"passed": False, "score": 0.0, "fail_reasons": [v["error"]],
                "metrics": {"schema": 0.0}, **base}
    out = v["output"]
    texts = [out["headline"], out["body"], out["cta"]]

    # HARD GATE 2 — compliance FLOOR (fail-closed; banned/unsafe/medical/guarantee)
    comp = compliance_floor(texts)
    if not comp.get("ok"):
        return {"passed": False, "score": 0.0,
                "fail_reasons": ["compliance: " + "; ".join(comp.get("errors", []))],
                "metrics": {"schema": 1.0, "compliance": 0.0}, "compliance_probe_error": comp.get("probe_error", False), **base}

    # SOFT metrics
    rubric, rubric_reasons = _rubric_score(out, task)
    cta = _cta_clarity(out["cta"])
    benefit = _benefit_alignment(out, task)

    # PENALTIES (capped)
    cost_pen = min(0.2, float(cost_usd) * 10.0)      # $0.02 → 0.2 cap
    lat_pen = min(0.2, float(latency_s) / 60.0)      # 12s → 0.2 cap
    score = round(0.45 * rubric + 0.30 * benefit + 0.25 * cta - cost_pen - lat_pen, 4)

    return {"passed": True, "score": max(0.0, score),
            "fail_reasons": rubric_reasons,
            "metrics": {"schema": 1.0, "compliance": 1.0, "rubric": rubric, "cta": cta,
                        "benefit": benefit, "cost_pen": round(cost_pen, 4), "lat_pen": round(lat_pen, 4)},
            **base}


def bootstrap_ci(scores, num_resamples: int = 2000, confidence: float = 0.95, seed: int = 0) -> dict:
    """STRUCTURED bootstrap CI (fixes ADAS's string fitness). Seeded → deterministic. No numpy dep."""
    scores = [float(s) for s in scores]
    if not scores:
        return {"mean": 0.0, "ci_low": 0.0, "ci_high": 0.0, "median": 0.0, "n": 0}
    rng = _random.Random(seed)
    k = len(scores)
    means = []
    for _ in range(num_resamples):
        means.append(sum(scores[rng.randrange(k)] for _ in range(k)) / k)
    means.sort()
    lo = means[int((1.0 - confidence) / 2.0 * num_resamples)]
    hi = means[min(num_resamples - 1, int((1.0 + confidence) / 2.0 * num_resamples))]
    return {"mean": round(sum(scores) / k, 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4),
            "median": round(means[num_resamples // 2], 4), "n": k}
