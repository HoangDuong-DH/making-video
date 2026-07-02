"""
evaluator — render-free PROXY fitness for the VIDEO-PLAN domain. STRUCTURED result, never a string fitness.

HONEST CAVEAT: this is a PROXY. It grades structure/pacing/transition/caption/asset heuristics grounded in the
written specs — it does NOT render, so it cannot certify visual quality. It GUIDES search; a human + a real render
(OUTSIDE this loop) DECIDE. Every threshold below is a documented, tunable heuristic, not a claim of truth.

HARD GATES (fail-closed -> score 0):  schema validity · >=3 shots · duration not grossly off target ·
                                       compliance FLOOR on captions+cta (reused via subprocess probe).
SOFT (0..1), each grounded:  arc (commercial-video) · pacing (ref-video/taste) · transition_fit (transitions.py) ·
                             caption_craft (taste-guardrail/baked-text) · asset_grounding (match-listing) ·
                             anti_slop (taste-guardrail).

    evaluate_plan(output, task, *, cost_usd=0, latency_s=0) -> dict
"""
from __future__ import annotations

import string

from adas_domains.koc_authoring.compliance_probe import compliance_floor
from adas_domains.koc_authoring.evaluator import _AI_TELL_RE, _VN_DIACRITICS, _has_vn, _tokens, bootstrap_ci  # shared
from adas_domains.video_plan_authoring.schemas import TRANSITIONS, validate_plan

# --- tunable heuristics (documented; grounded in the specs, NOT magic quality numbers) ----------------------
MIN_SHOTS = 3                         # a real ad needs >=3 beats (commercial-video arc)
MIN_PLAN_SECONDS = 30                 # HARD floor (video-min-duration rule) — mirrors taste_critic.MIN_SECONDS
# glyphs the render font (Montserrat + outline) drops a stacked mark on in ALL-CAPS — the whole
# CIRCUMFLEX/BREVE + ABOVE-MARK class (above-mark stacked on Â/Ê/Ô hat or Ă breve clips: THẤM→THÂM,
# THIẾU→THIÊU, CUỐI→CUÔI, SỐNG→SÔNG, MỖI→MÔI, ỒN→ÔN), plus Ỉ. UPPERCASE only: lowercase renders fine.
# NOT the dot-below class (Ậ Ệ Ộ Ặ): mark below hat, nothing clips. Keep ALIGNED with
# pixelle_video/services/taste_critic.py _FRAGILE_GLYPHS (isolation forbids importing across).
_FRAGILE_GLYPHS = set("ẤẦẨẪẾỀỂỄỐỒỔỖẮẰẲẴỈ")
DUR_HARD = (0.4, 2.5)                 # total/target outside this ratio band = broken (hard fail)
DUR_SOFT_TOL, DUR_SOFT_ZERO = 0.2, 0.6  # within +/-20% = full pacing marks; 0 at +/-60% (ref-video quick pacing)
AVG_BAND = (1.2, 6.0)                 # healthy average shot length (s) — quick but readable
MAX_CAPTION_WORDS = 12                # on-screen baked text stays readable (clip-quality-and-baked-text)
OVERUSE = 0.6                         # one asset used in >60% of shots = repetitive (match-listing / taste)
_SETTLE = {"fade_black", "dissolve"}  # transitions that let a CTA "land" (transitions.py: section/cta -> fade_black)
# clean baked-text: Vietnamese on-screen text = Latin + VN diacritics + digits/punct only. Non-Latin scripts
# (Hangul/Kana/Han/Cyrillic/Thai...) are leaks that must not ship (clip-quality baked-text + taste-guardrail).
_ALLOWED_LETTERS = set(string.ascii_lowercase) | _VN_DIACRITICS
_UNIT_PREFIX = {"ml", "g", "kg", "cm", "mm", "l", "gr"}   # a caption starting with a bare unit = garbled fragment

# role buckets for the narrative arc (commercial-video). Matching is substring, case-insensitive.
_OPENING = ("opening", "hook", "intro", "pain", "problem", "attention", "teaser")
_BENEFIT = ("benefit", "value", "feature", "ingredient", "usage", "demo", "how", "texture")
_PROOF = ("proof", "trust", "review", "social", "testimonial", "origin", "authentic", "result", "before")
_CTA = ("cta", "offer", "buy", "action", "purchase", "order")


def _role_in(role: str, bucket) -> bool:
    r = (role or "").lower()
    return any(k in r for k in bucket)


def _mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def _arc(shots: list) -> float:
    """Grounded: commercial-video narrative arc — open, deliver benefit, prove, then call to action."""
    checks = [
        _role_in(shots[0]["role"], _OPENING) and not _role_in(shots[0]["role"], _CTA),  # opens, not a CTA
        _role_in(shots[-1]["role"], _CTA),                                              # ends on a CTA
        any(_role_in(s["role"], _BENEFIT) for s in shots),                              # >=1 benefit beat
        any(_role_in(s["role"], _PROOF) for s in shots),                                # some proof/trust
    ]
    return round(_mean(1.0 if c else 0.0 for c in checks), 3)


def _pacing(shots: list, target: float) -> float:
    """Grounded: ref-video (quick, staggered) + taste (anti-mechanical uniformity)."""
    durs = [s["seconds"] for s in shots]
    total = sum(durs)
    r = total / target if target > 0 else 0.0
    off = abs(r - 1.0)
    dur_fit = 1.0 if off <= DUR_SOFT_TOL else max(0.0, 1.0 - (off - DUR_SOFT_TOL) / (DUR_SOFT_ZERO - DUR_SOFT_TOL))
    avg = total / len(durs)
    avg_fit = 1.0 if AVG_BAND[0] <= avg <= AVG_BAND[1] else 0.4
    variance_ok = 1.0 if len({round(d, 1) for d in durs}) > 1 else 0.0   # all-identical durations = mechanical
    return round(_mean([dur_fit, avg_fit, variance_ok]), 3)


def _transition_fit(shots: list) -> float:
    """Grounded: transitions.select_transition — valid vocabulary, variety, CTA settles."""
    trs = [(s.get("transition_in") or "").lower() for s in shots]
    valid_frac = _mean(1.0 if t in TRANSITIONS else 0.0 for t in trs)
    not_all_identical = 0.0 if (len(shots) >= 3 and len(set(trs)) == 1) else 1.0
    cta_settles = 1.0 if trs and trs[-1] in _SETTLE else 0.0
    return round(_mean([valid_frac, not_all_identical, cta_settles]), 3)


def _has_foreign_script(cap: str) -> bool:
    """True if any letter is neither ASCII nor a Vietnamese diacritic (e.g. Hangul 촉, kana, Han, Cyrillic)."""
    return any(ch.isalpha() and ch.lower() not in _ALLOWED_LETTERS for ch in (cap or ""))


def _clean_caption(cap: str) -> float:
    """Clean on-screen Vietnamese: no fragile glyph, capitalized start, no dangling unit fragment.
    (Foreign script is a HARD gate in evaluate_plan now — audit C-M1 — so it is not re-penalized here.)
    Grounded: clip-quality-bar-and-baked-text + taste-guardrail."""
    s = 1.0
    if any(ch in _FRAGILE_GLYPHS for ch in (cap or "")):
        s -= 0.25                                                 # font will drop a mark in caps (Ẫ→Ã, Ỉ→Í)
    toks = (cap or "").split()
    if toks and toks[0].lower().strip(".,!?:;") in _UNIT_PREFIX:
        s -= 0.25                                                 # "ml dùng…" — dangling unit fragment (garbled)
    first = next((ch for ch in (cap or "") if ch.isalnum()), "")
    if first and first.isalpha() and not first.isupper():
        s -= 0.15                                                 # weak coherence signal: not a capitalized start
    return max(0.0, round(s, 3))


def _caption_metrics(shots: list, cta_text: str, task: dict) -> dict:
    """Grounded: taste-guardrail (no slop) + clip-quality baked-text (short, readable, CLEAN Vietnamese)."""
    caps = [s["caption"] for s in shots]
    benefits = task.get("benefits") or ([task["key_benefit"]] if task.get("key_benefit") else [])
    btoks = set()
    for b in benefits:
        btoks |= _tokens(b)
    captoks = set()
    for c in caps:
        captoks |= _tokens(c)
    coverage = 1.0 if not btoks else round(len(btoks & captoks) / len(btoks), 3)
    tells = sum(len(_AI_TELL_RE.findall(c + " " + cta_text)) for c in caps)
    no_slop = max(0.0, 1.0 - 0.34 * tells)
    vn = 1.0 if _has_vn(" ".join(caps)) else 0.0
    length_ok = _mean(1.0 if len(c.split()) <= MAX_CAPTION_WORDS else 0.0 for c in caps)
    clean = _mean(_clean_caption(c) for c in caps)
    craft = round(_mean([coverage, no_slop, vn, length_ok, clean]), 3)
    return {"craft": craft, "clean": round(clean, 3), "coverage": coverage,
            "no_slop": round(no_slop, 3), "length_ok": round(length_ok, 3)}


def _asset_grounding(shots: list, task: dict) -> float:
    """Grounded: match-listing-visual-identity — use THIS listing's real assets, don't invent, don't over-reuse."""
    provided = set(task.get("assets") or [])
    if not provided:
        return 1.0
    refs = [s.get("asset_ref", "").strip() for s in shots if s.get("asset_ref", "").strip()]
    if not refs:
        return 0.3
    grounded = _mean(1.0 if r in provided else 0.0 for r in refs)
    coverage = round(len(refs) / len(shots), 3)
    counts = {r: refs.count(r) for r in set(refs)}
    over = max(counts.values()) / len(shots)
    over_pen = max(0.0, over - OVERUSE)
    return round(max(0.0, _mean([grounded, coverage]) - over_pen), 3)


def _anti_slop(shots: list) -> float:
    """Grounded: taste-guardrail — penalize duplicate captions + fully-templated uniformity."""
    caps = [s["caption"] for s in shots]
    dup_pen = round((len(caps) - len(set(caps))) / len(caps), 3)
    durs = {round(s["seconds"], 1) for s in shots}
    trs = {(s.get("transition_in") or "").lower() for s in shots}
    templated_pen = 0.3 if (len(shots) >= 3 and len(durs) == 1 and len(trs) == 1) else 0.0
    return round(max(0.0, 1.0 - dup_pen - templated_pen), 3)


def evaluate_plan(output, task: dict, *, cost_usd: float = 0.0, latency_s: float = 0.0) -> dict:
    base = {"cost_usd": round(float(cost_usd), 6), "latency_s": round(float(latency_s), 3)}

    # HARD GATE 1 — schema shape
    v = validate_plan(output)
    if not v["ok"]:
        return {"passed": False, "score": 0.0, "fail_reasons": [v["error"]], "metrics": {"schema": 0.0}, **base}
    plan = v["output"]
    shots = plan["shots"]
    cta_text = str(plan["cta"].get("text", ""))
    # audit C-H4: NEVER trust the plan's self-declared target — the BRIEF's target is the reference when present
    brief_target = task.get("target_seconds")
    target = float(brief_target) if brief_target else float(plan["target_seconds"])

    # HARD GATE 2 — enough beats
    if len(shots) < MIN_SHOTS:
        return {"passed": False, "score": 0.0, "fail_reasons": [f"only {len(shots)} shots (<{MIN_SHOTS})"],
                "metrics": {"schema": 1.0, "shots": len(shots)}, **base}

    # HARD GATE 3a — absolute duration floor (video-min-duration: every product video >= 30s)
    total = sum(s["seconds"] for s in shots)
    if total + 1e-6 < MIN_PLAN_SECONDS:
        return {"passed": False, "score": 0.0,
                "fail_reasons": [f"video {round(total,1)}s < {MIN_PLAN_SECONDS}s (hard rule video-min-duration)"],
                "metrics": {"schema": 1.0, "shots": len(shots), "seconds": round(total, 1)}, **base}

    # HARD GATE 3b — duration not grossly off the BRIEF target
    ratio = total / target if target > 0 else 0.0
    if not (DUR_HARD[0] <= ratio <= DUR_HARD[1]):
        return {"passed": False, "score": 0.0,
                "fail_reasons": [f"total {round(total,1)}s vs brief target {target}s (ratio {round(ratio,2)}) grossly off"],
                "metrics": {"schema": 1.0, "shots": len(shots), "duration_ratio": round(ratio, 2)}, **base}

    # HARD GATE 4 — compliance FLOOR on all captions + CTA (reused prod floor via subprocess probe)
    texts = [s["caption"] for s in shots] + [cta_text]
    comp = compliance_floor(texts)
    if not comp.get("ok"):
        return {"passed": False, "score": 0.0,
                "fail_reasons": ["compliance: " + "; ".join(comp.get("errors", []))],
                "metrics": {"schema": 1.0, "shots": len(shots), "compliance": 0.0},
                "compliance_probe_error": comp.get("probe_error", False), **base}

    # HARD GATE 5 — foreign script in on-screen text must NOT ship (audit C-M1: was only a soft penalty here,
    # while the production taste floor hard-fails it — the gates must agree or ADAS optimizes rejects)
    bad_script = [t for t in texts if _has_foreign_script(t)]
    if bad_script:
        return {"passed": False, "score": 0.0,
                "fail_reasons": [f"foreign script in on-screen text: {bad_script[0][:40]}"],
                "metrics": {"schema": 1.0, "shots": len(shots), "compliance": 1.0, "clean_text": 0.0}, **base}

    # SOFT metrics (grounded)
    arc = _arc(shots)
    pacing = _pacing(shots, target)
    transition = _transition_fit(shots)
    cap_m = _caption_metrics(shots, cta_text, task)
    caption = cap_m["craft"]
    asset = _asset_grounding(shots, task)
    anti = _anti_slop(shots)

    cost_pen = min(0.2, float(cost_usd) * 10.0)
    lat_pen = min(0.2, float(latency_s) / 60.0)
    score = round(0.22 * arc + 0.20 * caption + 0.18 * pacing + 0.15 * transition
                  + 0.15 * asset + 0.10 * anti - cost_pen - lat_pen, 4)

    metrics = {"schema": 1.0, "compliance": 1.0, "shots": len(shots), "duration_ratio": round(ratio, 2),
               "arc": arc, "pacing": pacing, "transition": transition, "caption": caption,
               "caption_clean": cap_m["clean"], "asset": asset, "anti_slop": anti,
               "cost_pen": round(cost_pen, 4), "lat_pen": round(lat_pen, 4)}
    weak = [k for k in ("arc", "pacing", "transition", "caption", "asset", "anti_slop") if metrics[k] < 0.5]
    return {"passed": True, "score": max(0.0, score),
            "fail_reasons": ([f"weak: {', '.join(weak)}"] if weak else []),
            "metrics": metrics, "proxy_caveat": "render-free proxy; human+render decide", **base}
