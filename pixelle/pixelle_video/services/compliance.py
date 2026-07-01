"""
compliance.py — Shopee/TikTok-VN cosmetic-ad compliance: SEMANTIC (category) judge + a THIN fail-closed floor.

Per the seller's directive: NO hardcoded keyword deny-list as *the* gate. An LLM judge that UNDERSTANDS the
forbidden CATEGORIES catches paraphrases a word-list misses ("đánh bay nám", "hồi phục tổn thương",
"trắng bật tông cấp tốc"…). A tiny deterministic floor remains only as a legal seatbelt for the gravest,
unambiguous medical/permanence/guarantee claims (fail-closed if the LLM errs / API dies).

Grounded (research 2026-07-01, sources in docs/superpowers/specs/2026-07-01-compliance-rubric.md):
- Nghị định 342/2025/NĐ-CP (hiệu lực 15/02/2026 — THAY THẾ 181/2013): mỹ phẩm không được gây hiểu nhầm là thuốc.
- Thông tư 06/2011/TT-BYT Điều 21.3 → nhúng ASEAN Cosmetic Claims Guideline (test 5 bước mỹ phẩm-vs-thuốc).
- Platform: Shopee 4.12, TikTok ("phóng đại/sai lệch y tế"; whitening cấm — brightening OK; disclaimer KHÔNG cứu claim y tế).

API:
    lint(spec)                     -> {ok, errors, warnings}     # THIN deterministic floor (fast, 0-token, fail-closed)
    review_semantic(texts, judge)  -> {findings:[{text,violates,category,why,rewrite}], ok}   # LLM category judge (primary)
    check(spec, judge=None)        -> {ok, errors, findings, warnings}   # floor ∪ semantic; ok iff neither trips
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Callable, Optional

_log = logging.getLogger("pixelle_video.compliance")

# ── the RUBRIC: the LLM judge's grounding. CATEGORIES + principle, not a keyword list. ──────────────
# (examples are illustrative teaching signal, NOT an exhaustive gate — the judge reasons by category.)
RUBRIC = """Bạn là chuyên viên pháp chế quảng cáo MỸ PHẨM Việt Nam (Nghị định 342/2025/NĐ-CP; Thông tư 06/2011/TT-BYT Điều 21.3 nhúng ASEAN Cosmetic Claims Guideline; chính sách Shopee/TikTok). Mỹ phẩm CHỈ được nêu công dụng LÀM ĐẸP BỀ NGOÀI, tạm thời, cần dùng đều; TUYỆT ĐỐI không được nói/gợi ý như THUỐC hay điều trị bệnh. Chấm THEO NGHĨA — bắt mọi cách diễn đạt (kể cả ẩn dụ, viết tắt, tiếng lóng) rơi vào các NHÓM cấm dưới đây, KHÔNG chỉ khớp từ khoá.

NHÓM CẤM:
1) Y TẾ / ĐIỀU TRỊ: gợi ý chữa/điều trị bệnh lý hay tổn thương da (mụn viêm/nội tiết, nám sâu, sẹo, viêm da, corticoid, nấm…). Vd cấm: "trị nám tận gốc", "đặc trị mụn", "phục hồi da nhiễm corticoid", "đánh bay/xoá sổ nám", "hồi phục tổn thương", "chữa/khỏi/dứt điểm". Danh nghĩa "bác sĩ/dược sĩ/bệnh viện khuyên dùng" cũng CẤM.
2) VĨNH VIỄN / TỨC THÌ / TUYỆT ĐỐI: hứa kết quả vĩnh viễn, không tái phát, tức thì, cấp tốc/thần tốc, dứt điểm, khỏi hẳn. Vd: "trắng da cấp tốc", "xoá nhăn vĩnh viễn", "hết nám sau 7 ngày", "hiệu quả tức thì".
3) BẢO ĐẢM / SIÊU NHẤT (guarantee & superlative vô căn cứ): "đảm bảo/cam kết 100% hiệu quả", "an toàn tuyệt đối", "không tác dụng phụ", "tốt nhất/số 1/duy nhất", "thần dược". (Lưu ý: "100% THÀNH PHẦN thiên nhiên / xuất xứ" là claim NGUỒN GỐC — CHẤP NHẬN nếu có cơ sở; chỉ cấm 100% khi nói HIỆU QUẢ/AN TOÀN.)
4) NGOÀI PHẠM VI MỸ PHẨM (chức năng thuốc/thiết bị y tế): kích thích mọc tóc/lông mi, giảm cân/giảm mỡ/giảm size, ngăn tiết mồ hôi hoàn toàn, tái tạo tế bào, thay đổi cấu trúc sinh học, diệt khuẩn/virus/nấm.

ĐƯỢC PHÉP (đừng gắn cờ): công dụng bề ngoài + động từ MỀM. Cấu trúc an toàn = "giúp / hỗ trợ / góp phần" + "làm sạch / cấp ẩm / làm dịu / làm sáng (brightening) / làm đều màu / làm mềm mịn / làm mờ / cải thiện vẻ ngoài / trông…". Xuất xứ (Nga/EU/Ba Lan) OK. "Chống lão hoá" chỉ OK khi nói vẻ NGOÀI ("giảm dấu hiệu lão hoá"), không nói đảo ngược lão hoá.

CÁCH VIẾT LẠI (gợi ý khi vi phạm): trị nám→"hỗ trợ làm mờ vết nám, làm đều màu da"; trị mụn→"hỗ trợ giảm mụn viêm, kiểm soát dầu"; khỏi hẳn→"cải thiện rõ sau vài tuần"; đảm bảo 100%→"đã được kiểm nghiệm"; trắng cấp tốc→"hỗ trợ làm sáng da"; tốt nhất→"được nhiều người tin dùng". Nguyên tắc: bỏ động từ chữa/tuyệt đối, thêm "giúp/hỗ trợ" + hiệu ứng bề ngoài.

TRẢ VỀ DUY NHẤT 1 JSON (không markdown), 1 phần tử / mỗi đoạn text được đưa, theo THỨ TỰ:
{"findings":[{"text": "<nguyên văn>", "violates": true|false, "category": 1|2|3|4|0, "why": "<ngắn gọn vì sao, 0 nếu hợp lệ>", "rewrite": "<bản viết lại hợp lệ, hoặc "" nếu đã ổn>"}]}"""

# ── the THIN FLOOR: gravest, high-precision, fail-closed. NOT the primary filter. ─────────────────
_FLOOR = [
    (r"\bđặc\s*trị\b", "đặc trị (điều trị y tế)"),
    (r"\b(điều\s*trị|chuyên\s*trị)\b", "điều trị (mỹ phẩm không phải thuốc)"),
    (r"\bchữa\s*(khỏi|bệnh|trị)\b", "chữa bệnh"),
    (r"\btrị\s+(mụn|nám|thâm|sẹo|viêm|nấm|bệnh|da\s*liễu|corticoid)", "trị + bệnh lý (điều trị)"),
    (r"\bung\s*thư\b", "bệnh lý nghiêm trọng"),
    (r"\bvĩnh\s*viễn\b", "vĩnh viễn (permanence)"),
    (r"không\s+(bao\s+giờ\s+)?mọc\s+lại", "không mọc lại (permanence)"),
    (r"\bdứt\s*điểm\b", "dứt điểm (khỏi hẳn tuyệt đối)"),
    (r"\btái\s*tạo\s*(tế\s*bào|cấu\s*trúc)", "tái tạo cấu trúc sinh học (drug-like)"),
]
_GUARANTEE_RE = re.compile(r"(hiệu\s*quả|đảm\s*bảo|cam\s*kết|an\s*toàn)\s*(tuyệt\s*đối|100\s*%)|100\s*%\s*(hiệu\s*quả|an\s*toàn)", re.IGNORECASE)
PCT_RE = re.compile(r"100\s*%")
ORIGIN_CTX = re.compile(r"(nga|xuất\s*xứ|chính\s*hãng|thành\s*phần|thiên\s*nhiên|origin)", re.IGNORECASE)
PRICE_RE = re.compile(
    r"\b\d{1,3}([.,]\d{3})+\s*(đ|vnđ|đồng)\b"
    r"|\b\d+([.,]\d+)?\s*(k|nghìn|ngàn)\b(?!\s*(đánh\s*giá|theo\s*dõi|lượt|sao|bán|người|follow|review|đã))",
    re.IGNORECASE,
)


def _walk_strings(obj: Any):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _walk_strings(v)


def _visible_texts(spec: dict) -> list[str]:
    return [t for t in _walk_strings(spec)
            if t and not t.startswith(("#", "rgba", "linear-", "radial-"))
            and not re.fullmatch(r"[\w./\\-]+\.(png|jpg|jpeg|mp4|wav|mp3)", t or "")]


def lint(spec: dict) -> dict:
    """THIN deterministic FLOOR (fast, 0-token, fail-CLOSED). The gravest/unambiguous claims only —
    the semantic judge (check) does the comprehensive category work. Returns {ok, errors, warnings}."""
    errors: list[str] = []
    warnings: list[str] = []
    for t in _visible_texts(spec):
        low = t.lower()
        for pat, label in _FLOOR:
            if re.search(pat, low):
                errors.append(f"[floor] '{label}' trong: \"{t}\"")
        if _GUARANTEE_RE.search(t):                        # only "100%/tuyệt đối HIỆU QUẢ/AN TOÀN" is a floor block;
            errors.append(f"[floor] bảo đảm/hiệu quả tuyệt đối trong: \"{t}\"")   # bare "100%" (thành phần/không chứa/hài lòng) → semantic judges in context (no false-positive hard block)
        if PRICE_RE.search(t):
            warnings.append(f"giá cứng trên màn hình: \"{t}\" — nên dùng ưu đãi/đã-bán")
    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


def _repair_json(text: str):
    if not text:
        return None
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\n?|\n?```$", "", t).strip()
    s, e = t.find("{"), t.rfind("}")
    if s != -1 and e != -1:
        t = t[s:e + 1]
    for attempt in (t, re.sub(r",\s*([}\]])", r"\1", t)):
        try:
            return json.loads(attempt)
        except Exception:
            continue
    return None


def review_semantic(texts: list[str], judge: Callable[[str], str], product: str = "") -> dict:
    """PRIMARY intelligence: an LLM judges each text by CATEGORY against RUBRIC (catches paraphrases the
    floor can't) and proposes a compliant rewrite. `judge(prompt)->str` is any structured-text LLM
    (e.g. brief_to_native.make_claude_complete). Returns {ok, findings:[{text,violates,category,why,rewrite}]}.
    Fail-OPEN on a broken/empty judge response (the floor already covers the gravest, fail-CLOSED)."""
    texts = [t for t in texts if t and t.strip()]
    if not texts:
        return {"ok": True, "findings": [], "parsed": True}
    prompt = (RUBRIC
              + (f"\n\nBỐI CẢNH SẢN PHẨM (xét claim có nằm trong phạm vi mỹ phẩm không): {product}" if product else "")
              + "\n\nCÁC ĐOẠN TEXT CẦN CHẤM (đúng thứ tự):\n" + json.dumps(texts, ensure_ascii=False, indent=1))
    try:
        raw = judge(prompt)
    except Exception as e:                                 # no key / API error → fail-OPEN to the floor (logged, observable)
        _log.warning("compliance semantic judge call FAILED (%s) — degraded to FLOOR-ONLY for this call", e)
        return {"ok": True, "findings": [], "parsed": False}
    crit = _repair_json(raw)
    if crit is None:
        _log.warning("compliance semantic judge returned UNPARSEABLE output — degraded to FLOOR-ONLY for this call")
    findings = (crit or {}).get("findings", []) if isinstance(crit, dict) else []
    violations = [f for f in findings if isinstance(f, dict) and f.get("violates")]
    return {"ok": len(violations) == 0, "findings": findings, "parsed": crit is not None}


def check(spec: dict, judge: Optional[Callable[[str], str]] = None, product: str = "") -> dict:
    """Full gate = deterministic FLOOR (always) ∪ SEMANTIC (if a judge is supplied).
    ok = no floor error AND no semantic violation. Findings carry category + compliant rewrite.
    `semantic_attempted` is ALWAYS present so callers distinguish 'no judge' from 'judge ran'."""
    floor = lint(spec)
    out = {"ok": floor["ok"], "errors": floor["errors"], "warnings": floor["warnings"],
           "findings": [], "semantic_attempted": judge is not None, "semantic_parsed": None}
    if judge is not None:
        sem = review_semantic(_visible_texts(spec), judge, product)
        out["findings"] = sem["findings"]
        out["semantic_parsed"] = sem.get("parsed", False)
        if not sem["ok"]:
            out["ok"] = False
    return out


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    spec = json.load(open(sys.argv[1], encoding="utf-8-sig")) if len(sys.argv) > 1 else {"shots": [{"caption": "kem đặc trị nám vĩnh viễn, hiệu quả 100%"}]}
    r = lint(spec)
    print("FLOOR:", "OK" if r["ok"] else "BLOCKED")
    for e in r["errors"]:
        print("  ERROR  :", e)
    for w in r["warnings"]:
        print("  warning:", w)
    sys.exit(0 if r["ok"] else 2)
