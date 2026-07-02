"""
taste_critic — anti-AI-slop gate for a video before it's "done" (roadmap #2). Operationalizes the `video-taste`
skill as a 2-layer check over the NativeReel data:

  FLOOR (deterministic, this file): a SUBSET of the video-taste anti-default list that is decidable from data —
      HARD (video <30s, foreign-script in on-screen text) + SOFT (transition monotony, uniform durations,
      >12-word captions, empty superlatives, duplicate captions, em-dash abuse). Items that need pixels or the
      full arc (CTA-settle, bottle-overuse, font-glyph coverage, arc order) are NOT floor-checked — they are the
      vision judge's job (editor_critic) / future work; the floor never claims to be the whole rubric.
  JUDGE (semantic, injected): an LLM-VISION judge over rendered key-frames scores gu/slop per the video-taste
      rubric. Dependency-injected + optional → degrades to the floor when absent or failing (like compliance).

    taste_floor(data, fps=30) -> {ok, hard_fail, issues:[{code,severity,msg}], seconds}
    review_taste(data, *, judge=None, frames=None, fps=30) -> {ok, score, judge_attempted, issues, floor}
"""
from __future__ import annotations

import re
import string
from typing import Callable, Optional

MIN_SECONDS = 30                      # video-min-duration rule
MAX_CAPTION_WORDS = 12                # on-screen baked text stays readable
JUDGE_PASS = 0.6                      # vision-judge score gate
# glyphs Montserrat (the headline font, with text-shadow OUTLINE) drops a stacked mark on in ALL-CAPS —
# verified by torture-render 2026-07-02: Ẫ→Â, Ề→Ê, Ằ→Ă drop; Ấ Ố Ớ Ô Ỉ Ậ render CORRECTLY (the earlier
# Ỉ/Ấ failures were the Be Vietnam Pro detour + long-diagonal outline, both reverted). UPPERCASE only —
# lowercase renders fine ("vẫn", "chỉ" are everyday Vietnamese). Flag so the author rewords BEFORE render.
# + Ồ→Ô drop verified on the lala_opposites_v2 render 2026-07-02 ("ỒN ÀO" headline baked as "ÔN ÀO") —
#   same grave-over-circumflex class as Ề. KCap headline path only (the cta urgency pill renders Ầ fine),
#   but the floor can't tell surfaces apart, so only evidence-confirmed broken glyphs go in this set.
_FRAGILE_GLYPHS = set("ẪỀẰỒ")

# empty superlatives (word-boundary matched so "số 1" does NOT hit "số 12").
# Keep ALIGNED with adas_domains/koc_authoring/evaluator.py _AI_TELL (isolation forbids importing across).
_SUPERLATIVE_RE = re.compile(
    r"\b(?:tốt nhất|số 1|số một|hoàn hảo|tuyệt vời|thần kỳ|duy nhất|vô địch|đỉnh nhất)\b", re.IGNORECASE)
# Vietnamese = Latin + these diacritic letters; any other alpha char = a foreign-script leak (Hangul/kana/Han…)
_VN_DIACRITICS = set("ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ")
_ALLOWED_LETTERS = set(string.ascii_lowercase) | _VN_DIACRITICS

# on-screen text surfaces across ALL NativeReel beat types (colors like `c` / asset refs like `src` excluded)
_SCALAR_KEYS = ("stickerText", "subLine", "urgency", "button", "cardTitle", "cardSub", "header",
                "footerSticker", "topSticker", "bigNumber", "subSticker")
_LIST_KEYS = ("pains", "chips", "badges", "pills")
_NESTED_KEYS = {"cards": ("n", "s"), "steps": ("n", "tag", "t"), "items": ("name", "sub"),
                "bottles": ("n", "r"), "reviews": ("u", "t", "c")}


def _texts(beats: list) -> list[str]:
    """Every on-screen text string across all beat types. Skips asset refs (`src`) and color fields (`c` in
    cards/steps/items/bottles). Tolerant of non-string values (never raises)."""
    out: list[str] = []
    for b in beats or []:
        if not isinstance(b, dict):
            continue
        for h in (b.get("headline") or []):
            if isinstance(h, str) and h.strip():
                out.append(h)
            elif isinstance(h, dict) and isinstance(h.get("t"), str) and h["t"].strip():
                out.append(h["t"])
        for k in _SCALAR_KEYS:
            v = b.get(k)
            if isinstance(v, str) and v.strip():
                out.append(v)
        for k in _LIST_KEYS:
            for v in (b.get(k) or []):
                if isinstance(v, str) and v.strip():
                    out.append(v)
        for k, subkeys in _NESTED_KEYS.items():
            for item in (b.get(k) or []):
                if isinstance(item, dict):
                    for sk in subkeys:
                        v = item.get(sk)
                        if isinstance(v, str) and v.strip():
                            out.append(v)
    return out


def _has_foreign_script(s: str) -> bool:
    return any(ch.isalpha() and ch.lower() not in _ALLOWED_LETTERS for ch in (s or ""))


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _seconds(data: dict, fps: int) -> float:
    # clamp per-beat: a nonsensical negative dur must not cancel real footage (or fake-shorten the video)
    total = sum(max(0.0, float(b.get("dur"))) for b in (data.get("beats") or [])
                if isinstance(b, dict) and _is_num(b.get("dur")))
    return total / fps if fps else 0.0


def taste_floor(data: dict, fps: int = 30) -> dict:
    beats = [b for b in (data.get("beats") or []) if isinstance(b, dict)]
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
    present_trs = [b.get("transitionIn") for b in beats if b.get("transitionIn")]
    if len(beats) >= 3 and len(present_trs) == len(beats) and len(set(present_trs)) == 1:
        add("transition_monotony", "soft", "mọi shot dùng cùng 1 transition")   # unknown/absent ≠ uniform
    if len(beats) >= 3 and not present_trs:
        # the REAL production monotony (audit C-H3): nobody authored transitions → engine defaults every
        # junction to the same dissolve. apply_transitions in editor.finalize should have filled these.
        add("transition_unset", "soft", "chưa author transition — mọi junction sẽ là dissolve mặc định")
    durs = [b.get("dur") for b in beats if _is_num(b.get("dur"))]
    if len(durs) >= 3 and len(set(durs)) == 1:
        add("duration_uniform", "soft", "thời lượng shot đồng đều = máy móc")
    for t in texts:
        if len(t.split()) > MAX_CAPTION_WORDS:
            add("caption_length", "soft", f"caption > {MAX_CAPTION_WORDS} từ: {t[:40]}")
        m = _SUPERLATIVE_RE.search(t)
        if m:
            add("superlative", "soft", f"superlative rỗng '{m.group()}': {t[:40]}")
        if t.count("—") >= 2:
            add("em_dash", "soft", f"em-dash lạm dụng: {t[:40]}")
    long_caps = [t for t in texts if len(t.split()) > 2]   # ignore short chips/brand labels
    if len(long_caps) != len(set(long_caps)):
        add("duplicate_caption", "soft", "caption trùng lặp giữa các shot")
    bad_glyphs = sorted({ch for t in texts for ch in t if ch in _FRAGILE_GLYPHS})
    if bad_glyphs:
        add("fragile_glyph", "soft", f"glyph font render sai dấu — đổi từ: {' '.join(bad_glyphs)}")

    hard_fail = any(i["severity"] == "hard" for i in issues)
    return {"ok": not hard_fail, "hard_fail": hard_fail, "issues": issues, "seconds": round(secs, 1)}


def review_taste(data: dict, *, judge: Optional[Callable] = None,
                 frames: Optional[list] = None, fps: int = 30) -> dict:
    """Floor + optional injected vision judge. `judge(frames) -> {score, issues}`; on absence/failure/bad output,
    degrade to the deterministic floor (never crashes the pipeline). Score is forced to 0 when the floor hard-fails
    (a hard-failed video is not 'good' no matter what the judge says)."""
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
            result["score"] = round(score, 3) if floor["ok"] else 0.0    # hard fail ⇒ score 0 regardless
            result["issues"] = list(floor["issues"]) + jissues
            result["ok"] = floor["ok"] and score >= JUDGE_PASS
            result["judge"] = v
        except Exception as e:                      # vision API down / bad output → degrade to floor
            result["judge_error"] = str(e)
    return result
