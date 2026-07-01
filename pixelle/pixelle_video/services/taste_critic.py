"""
taste_critic — anti-AI-slop gate for a video before it's "done" (roadmap #2). Operationalizes the `video-taste`
skill as a 2-layer check over the NativeReel data:

  FLOOR (deterministic, this file): the video "AI-tell" list from video-taste — hard fails (video <30s,
      foreign script in on-screen text) + soft flags (transition monotony, uniform durations, >12-word captions,
      empty superlatives, duplicate captions).
  JUDGE (semantic, injected): an LLM-VISION judge over rendered key-frames scores gu/slop per the video-taste
      rubric. Dependency-injected + optional → degrades to the floor when absent or failing (like compliance).

    taste_floor(data, fps=30) -> {ok, hard_fail, issues:[{code,severity,msg}], seconds}
    review_taste(data, *, judge=None, frames=None, fps=30) -> {ok, score, judge_attempted, issues, floor}
"""
from __future__ import annotations

import string
from typing import Callable, Optional

MIN_SECONDS = 30                      # video-min-duration rule
MAX_CAPTION_WORDS = 12                # on-screen baked text stays readable
JUDGE_PASS = 0.6                      # vision-judge score gate

_SUPERLATIVES = ("tốt nhất", "số 1", "số một", "hoàn hảo", "thần kỳ", "duy nhất", "vô địch", "đỉnh nhất")
# Vietnamese = Latin + these diacritic letters; any other alpha char = a foreign-script leak (Hangul/kana/Han…)
_VN_DIACRITICS = set("ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ")
_ALLOWED_LETTERS = set(string.ascii_lowercase) | _VN_DIACRITICS
_TEXT_KEYS = ("stickerText", "subLine", "urgency", "button", "cardTitle", "cardSub",
              "header", "footerSticker", "topSticker")


def _texts(beats: list) -> list[str]:
    """All on-screen text strings across beats (headlines + known text keys + pill/pain lists). Skips asset refs."""
    out: list[str] = []
    for b in beats or []:
        for h in (b.get("headline") or []):
            if isinstance(h, dict) and str(h.get("t", "")).strip():
                out.append(h["t"])
        for k in _TEXT_KEYS:
            v = b.get(k)
            if isinstance(v, str) and v.strip():
                out.append(v)
        for k in ("pains", "chips", "badges"):
            for v in (b.get(k) or []):
                if isinstance(v, str) and v.strip():
                    out.append(v)
    return out


def _has_foreign_script(s: str) -> bool:
    return any(ch.isalpha() and ch.lower() not in _ALLOWED_LETTERS for ch in (s or ""))


def _seconds(data: dict, fps: int) -> float:
    total = sum(b.get("dur", 0) for b in (data.get("beats") or []) if isinstance(b.get("dur"), (int, float)))
    return total / fps if fps else 0.0


def taste_floor(data: dict, fps: int = 30) -> dict:
    beats = data.get("beats") or []
    texts = _texts(beats)
    issues: list[dict] = []

    def add(code, severity, msg):
        issues.append({"code": code, "severity": severity, "msg": msg})

    # HARD — must not ship
    secs = _seconds(data, fps)
    if secs + 1e-6 < MIN_SECONDS:
        add("duration", "hard", f"video {secs:.1f}s < {MIN_SECONDS}s")
    for t in texts:
        if _has_foreign_script(t):
            add("foreign_script", "hard", f"ký tự lạ (không phải tiếng Việt sạch): {t[:40]}")

    # SOFT — AI-slop warnings
    trs = [(b.get("transitionIn") or "dissolve") for b in beats]
    if len(beats) >= 3 and len(set(trs)) == 1:
        add("transition_monotony", "soft", "mọi shot dùng cùng 1 transition")
    durs = [b.get("dur") for b in beats if isinstance(b.get("dur"), (int, float))]
    if len(durs) >= 3 and len(set(durs)) == 1:
        add("duration_uniform", "soft", "thời lượng shot đồng đều = máy móc")
    for t in texts:
        if len(t.split()) > MAX_CAPTION_WORDS:
            add("caption_length", "soft", f"caption > {MAX_CAPTION_WORDS} từ: {t[:40]}")
        low = t.lower()
        for s in _SUPERLATIVES:
            if s in low:
                add("superlative", "soft", f"superlative rỗng '{s}': {t[:40]}")
                break
    if len(texts) != len(set(texts)):
        add("duplicate_caption", "soft", "caption trùng lặp giữa các shot")

    hard_fail = any(i["severity"] == "hard" for i in issues)
    return {"ok": not hard_fail, "hard_fail": hard_fail, "issues": issues, "seconds": round(secs, 1)}


def review_taste(data: dict, *, judge: Optional[Callable] = None,
                 frames: Optional[list] = None, fps: int = 30) -> dict:
    """Floor + optional injected vision judge. `judge(frames) -> {score, issues}`; on absence/failure, degrade
    to the deterministic floor (never crashes the pipeline)."""
    floor = taste_floor(data, fps)
    soft = [i for i in floor["issues"] if i["severity"] == "soft"]
    base = max(0.0, round(1.0 - 0.12 * len(soft), 3)) if floor["ok"] else 0.0
    result = {"floor": floor, "judge_attempted": False, "score": base,
              "ok": floor["ok"], "issues": list(floor["issues"])}

    if judge is not None and frames:
        result["judge_attempted"] = True
        try:
            v = judge(frames) or {}
            score = float(v.get("score", base))
            jissues = [{"code": "judge", "severity": "soft", "msg": str(x)} for x in (v.get("issues") or [])]
            result["score"] = round(score, 3)
            result["issues"] = list(floor["issues"]) + jissues
            result["ok"] = floor["ok"] and score >= JUDGE_PASS
            result["judge"] = v
        except Exception as e:                      # vision API down / bad output → degrade to floor
            result["judge_error"] = str(e)
    return result
