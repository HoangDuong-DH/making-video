"""
compliance.py — deterministic Shopee-VN ad-compliance lint (hard gate).

Runs on a ContentSpec OR a compiled ShotPlan: walks every human-visible / spoken text field and
flags forbidden efficacy claims, hard prices, and permanent-hair-removal implications. NEVER trust
the LLM for compliance — this regex gate is renderer/voice-agnostic and runs before every render.

Returns {"ok": bool, "errors": [...], "warnings": [...]}. errors => block render (fail-closed).

Standards encoded (from the seller's brief):
- FORBIDDEN efficacy: trị/đặc trị/chữa/diệt khuẩn/khử trùng/vĩnh viễn/tái tạo/tuyệt đối, and
  "100%" used as EFFICACY. "100% NGA" / "XUẤT XỨ 100%" (origin) is ALLOWED.
- NO hard price on-screen (use urgency / 'đã bán' instead).
- Hair-removal must not imply permanence ('vĩnh viễn', 'không mọc lại').
"""
from __future__ import annotations

import re
from typing import Any

# efficacy / medical claims that are never allowed
FORBIDDEN = [
    (r"\bđặc\s*trị\b", "đặc trị (medical claim)"),
    (r"\btrị\s+(mụn|nám|thâm|sẹo|lông|bệnh|viêm|nấm)", "trị + bệnh lý (medical claim)"),
    (r"\bchữa\s+(khỏi|bệnh|trị)", "chữa bệnh (medical claim)"),
    (r"\bdiệt\s*khuẩn\b", "diệt khuẩn"),
    (r"\bkhử\s*trùng\b", "khử trùng"),
    (r"\bvĩnh\s*viễn\b", "vĩnh viễn (permanence claim)"),
    (r"\btái\s*tạo\b", "tái tạo (efficacy claim)"),
    (r"\btuyệt\s*đối\b", "tuyệt đối (absolute claim)"),
    (r"không\s+(bao\s+giờ\s+)?mọc\s+lại", "không mọc lại (permanence)"),
    (r"hết\s+lông\s+vĩnh", "hết lông vĩnh viễn (permanence)"),
]
# "100%" is forbidden UNLESS it reads as origin (NGA / xuất xứ / chính hãng nearby)
PCT_RE = re.compile(r"100\s*%")
ORIGIN_CTX = re.compile(r"(nga|xuất\s*xứ|chính\s*hãng|origin)", re.IGNORECASE)
# hard price on-screen
# hard price on-screen — but NOT social-proof counts ("77.8k đánh giá", "133.5k theo dõi", "500+ đã bán")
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


def lint(spec: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    texts = [t for t in _walk_strings(spec) if t and not t.startswith(("#", "rgba", "linear-", "radial-"))
             and not re.fullmatch(r"[\w./\\-]+\.(png|jpg|jpeg|mp4|wav|mp3)", t or "")]

    for t in texts:
        low = t.lower()
        for pat, label in FORBIDDEN:
            if re.search(pat, low):
                errors.append(f"FORBIDDEN '{label}' in: \"{t}\"")
        for m in PCT_RE.finditer(t):
            window = t[max(0, m.start() - 18): m.end() + 18]
            if not ORIGIN_CTX.search(window):
                errors.append(f"'100%' as efficacy (not origin) in: \"{t}\" — frame as 'XUẤT XỨ 100% NGA'")
        if PRICE_RE.search(t):
            warnings.append(f"hard price on-screen in: \"{t}\" — prefer urgency/đã-bán")

    # require urgency + trust signals somewhere in the CTA
    blob = " ".join(texts).lower()
    if not re.search(r"(đã\s*bán|ưu\s*đãi|có\s*hạn|flash|số\s*lượng)", blob):
        warnings.append("no urgency signal found (đã bán / ưu đãi có hạn) — weakens conversion")
    if not re.search(r"(đổi\s*trả|chính\s*hãng|freeship|theo\s*dõi\s*shop)", blob):
        warnings.append("no trust/CTA signal found (đổi trả / chính hãng / freeship / theo dõi shop)")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


if __name__ == "__main__":
    import json
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows console is cp1252
    except Exception:
        pass
    spec = json.load(open(sys.argv[1], encoding="utf-8-sig"))  # tolerate BOM
    r = lint(spec)
    print("OK" if r["ok"] else "BLOCKED")
    for e in r["errors"]:
        print("  ERROR  :", e)
    for w in r["warnings"]:
        print("  warning:", w)
    sys.exit(0 if r["ok"] else 2)
