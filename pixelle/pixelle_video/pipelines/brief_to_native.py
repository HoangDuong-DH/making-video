"""
brief_to_native — PHASE 2 "BRAIN": ProductBrief → NativeReel data dict (authored by an LLM) → MP4.

Closes the loop on the data-driven native-KOC system: instead of a human authoring the beats/captions/
theme by hand, an LLM AUTHORS the `NativeReel` data dict from a ProductBrief, grounded in the
commercial-video skill + a hard compliance gate. Native brain = the Anthropic Claude API (the craft skill
is Claude-tuned) via `make_claude_complete`; any OpenAI-compat provider works via `make_llm_complete`.

Pipeline:
    ProductBrief ─author(LLM, BEAT_SPEC+skill+compliance)→ data dict ─compliance.lint(captions/VO)→ ok?
                 ─render_native_sync(composition="NativeReel")→ MP4

ProductBrief (de-timed authoring input — NO frame numbers; durations come from VO via the asset layer):
    {
      "brand": "EVELINE", "product": "Nước tẩy trang Eveline Aloe + Collagen 500ml",
      "palette": "aloe green / emerald, gold for trust",     # hint → theme colors
      "insight": "...", "arc": [...], "usp": [...], "pod": [...], "pains": [...],
      "ingredients": [...], "trust": [...], "cta": {...},
      "assets": {                                            # bare filenames already in public/
        "bottle": "aloe_bottle.png", "bgm": "bgm.mp3",
        "footage": {"hero":"alo_leaf.mp4","pain":"aloe_pain.mp4","demo":"aloe_demo.mp4","cta":"aloe_skin.mp4"},
        "vo": [{"id":"hero","src":"avo1_hero_p.mp3","dur":232}, ...]  # dur in frames@30 (from ffprobe)
      }
    }

The LLM returns ONLY a JSON object matching NativeReel props ({theme, bottle, bgm, beats[]}); each beat
carries its `dur` (from the matching VO dur + pad) and a `vos:[{src,offset}]`. We re-lint + render.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable, Optional

# Beat-type spec the LLM must follow (mirrors NativeReel.tsx Beat union).
BEAT_SPEC = """
NativeReel data = {theme, bottle, logo, bgm, bgm_id, brand, beats_rationale, voiceover_lines?, beats[]}.
  - logo = optional brand/logo image from PRODUCT BRIEF assets only; never borrow another product's logo.
theme = {bg, goldBg, ink, cardInk, accent, mint, hot, gold, orange, fillBlend, baseColor}
  - theme.palette_source MUST be "listing_visual_identity"; choose colors from the current product's
    listing_visual_identity only, not from prior products.
  - bg/goldBg = CSS radial-gradient strings. Theme must be DEEP (not bright/glaring) so the product pops.
  - trust beat tone-SHIFTS to goldBg (warm gold/EU). hot = KCap highlight (light gold). ink = text stroke (very dark).
bgm_id = one id from PRODUCT BRIEF authoring_policy.allowed_bgm_ids; bgm remains the concrete engine file.
beats_rationale = short product-grounded explanation of why this beat structure follows concept/listing.
beats[] (each has integer `dur` in frames@30 and optional `vos:[{src, offset}]`):
  - footageCaption: {src, headline:[{t,hot?}], pos?, size?, punch?, dark?, blur?, stickerTop?, stickerText?, bottle?, bottleH?, bottleYoff?, badges?[]}
  - painList:       {src, headline:[{t,hot?}], pains:[str]}  (3 pains, ALL-CAPS, with ✕)
  - productChips:   {stickerText, chips:[str], subLine?, chipDelay?, subAt?, bottleH?, bottleYoff?}  (objection-killer; bottle + gold sticker + ✓chips)
  - valueCards:     {headline, bigNumber?, cards:[{n,s,c}], subSticker?, bottleH?, bottleYoff?}  (c = hex color per card)
  - ingredientMacros:{items:[{src,name,sub,c}]}  (3 macro clips with labels)
  - steps:          {headline, steps:[{n?,tag?,t,c}], footerSticker?, bottleH?, bottleYoff?}
  - trust:          {stickerText, cardTitle, cardSub, bottleH?, bottleYoff?}  (renders on gold bg)
  - reviews:        {src, header, reviews:[{u,c,t,v}]}  (Shopee-style; u like "n***a"; keep review text sentence-case = authentic)
  - cta:            {topSticker, urgency, button, pills:[str], bgSrc?, bottleH?, bottleYoff?}
  - comboBottles:   {headline, bottles:[{src,n,r,c}], footerSticker?}
  - Do NOT nest a beat payload under its type key. Example: use {type:"footageCaption", src, headline}, never
    {type:"footageCaption", footageCaption:{src, headline}}.
voiceover_lines, when needed, lives at ROOT as [{id, beat_index, text}], not inside beats.
RULES (commercial-video skill TẦNG 10):
  - ALL-CAPS for design text within a scene (reviews stay sentence-case). Bottle prominent (hero ~1000, others >=500);
    sticker `top` must NOT overlap the bottle cap (push bottleYoff less negative). Arc = native-KOC (hook→pain→…→trust→cta).
  - Each beat dur ≈ its VO dur (frames) + ~24f pad; place vos at offset ~6-8. Total >= 30s ALWAYS (hard rule), aim 30-45s.
  - Beats MAY set `transitionIn` (cut|dissolve|fade_black|wipe|slide|zoom|whip) per junction; any you leave unset
    is filled automatically by the content-adaptive selector in editor.finalize — vary, never one type everywhere.
  - GLYPH: on-screen text must NOT contain UPPERCASE "Ẫ", "Ề" or "Ằ" (render font drops a mark) — reword instead.
COMPLIANCE (HARD — the deterministic FLOOR; the semantic judge in editor.finalize decides by MEANING/category,
  so paraphrases are also caught — write clean copy, don't keyword-dodge): no trị/đặc trị/chữa/100%/hiệu quả
  tuyệt đối/vĩnh viễn/tái tạo on-screen or in VO.
  "EU/Nga/Ba Lan" = ORIGIN only. No hard price (use "ưu đãi/combo"). Pains describe experience, not medical claims.
"""

SYS = (
    "Bạn là giám đốc sáng tạo video quảng cáo Shopee VN theo phong cách NATIVE-KOC (review người thật). "
    "Tác giả 1 data dict cho composition NativeReel từ ProductBrief, bám sát BEAT_SPEC và TUÂN THỦ compliance. "
    "CHỈ trả về 1 JSON object hợp lệ (không markdown, không giải thích)."
)


def build_prompt(brief: dict) -> str:
    return (
        f"{SYS}\n\n=== BEAT_SPEC ===\n{BEAT_SPEC}\n\n=== PRODUCT BRIEF ===\n"
        f"{json.dumps(brief, ensure_ascii=False, indent=1)}\n\n"
        "Yêu cầu: chỉ dùng asset src có trong PRODUCT BRIEF assets.bottle/listing_images/footage. "
        "Nếu assets.vo có sẵn thì map từng câu VO vào đúng beat, set beat.dur = vo.dur + 24 và vos=[{src: vo.src, offset: 6-8}]. "
        "Nếu VO chưa có và voiceover_plan.status='generatable' thì viết voiceover_lines ở ROOT dạng [{id,beat_index,text}] và tạm OMIT vos để bước VieNeu sinh sau. "
        "Nếu assets.footage trống thì dùng listing_images/product cutout hiện có, không tự bịa footage filename. "
        "theme deep + tone-shift gold ở trust; "
        "theme.palette_source='listing_visual_identity'; chọn bgm_id từ authoring_policy.allowed_bgm_ids; "
        "viết beats_rationale bám concept/listing; chữ HOA; chai prominent không bị sticker đè. "
        "Trả JSON {theme, bottle, bgm, bgm_id, brand, beats_rationale, voiceover_lines?, beats}. Không nest payload dưới key trùng type."
    )


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?|\n?```$", "", text).strip()
    # grab the outermost {...}
    s, e = text.find("{"), text.rfind("}")
    if s == -1 or e == -1:
        raise ValueError("LLM returned no JSON object")
    return json.loads(text[s:e + 1])


_SIZE = {"xl": 80, "lg": 72, "md": 62, "sm": 52}
_MARKER = re.compile(r"^\s*[✓✔✕✗×•·]+\s*")            # leading bullet/check the renderer adds ITSELF
_COLORISH = re.compile(r"^\s*(rgb|rgba|hsl|hsla|#)", re.I)

def _strip_marker(s: str) -> str:
    return _MARKER.sub("", s).strip() if isinstance(s, str) else s

def _coerce_headline(h):
    """KCap calls headline.map(ln => ln.t) — it MUST be a list of {t,hot?}. LLMs sometimes emit a bare
    string or a list of strings; coerce both so the RENDER (not just the QA lint) never crashes."""
    if isinstance(h, str):
        return [{"t": h}]
    if isinstance(h, list):
        return [({"t": x} if isinstance(x, str) else x) for x in h]
    return h


def _normalize_voiceover_line(line: Any, *, beat_index: int, fallback_id: str) -> dict[str, Any] | None:
    if isinstance(line, str):
        text = line.strip()
        return {"id": fallback_id, "beat_index": beat_index, "text": text} if text else None
    if isinstance(line, dict):
        text = str(line.get("text", "")).strip()
        if not text:
            return None
        return {
            "id": str(line.get("id") or fallback_id),
            "beat_index": int(line.get("beat_index", beat_index)),
            "text": text,
        }
    return None


def _flatten_nested_beat_payload(beat: dict[str, Any]) -> None:
    beat_type = beat.get("type")
    nested = beat.get(beat_type) if isinstance(beat_type, str) else None
    if not isinstance(nested, dict):
        return
    for key, value in nested.items():
        if key not in beat:
            beat[key] = value
    beat.pop(beat_type, None)
    if isinstance(beat.get("bottle"), str):
        beat["bottle"] = True

def normalize_native_data(data: dict) -> dict:
    """Coerce loose/semantic LLM values to the exact shapes NativeReel expects (robustness layer).
    LLMs emit pos:"bottom", size:"xl", blur:true, headline:"..." (string), or pains/chips with a ✕/✓ already —
    map them so the render never breaks and the renderer's own markers don't double up."""
    th = data.get("theme")
    if isinstance(th, dict):                              # fillBlend is a gradient COLOR stop; "screen" etc. breaks it
        fb = th.get("fillBlend", "")
        if not (isinstance(fb, str) and _COLORISH.match(fb)):
            th["fillBlend"] = "rgba(20,90,60,0.16)"
    root_voiceover_lines: list[dict[str, Any]] = []
    for index, line in enumerate(data.get("voiceover_lines", []) or []):
        normalized = _normalize_voiceover_line(line, beat_index=index, fallback_id=f"vo{index + 1}")
        if normalized:
            root_voiceover_lines.append(normalized)
    for beat_index, b in enumerate(data.get("beats", [])):
        if not isinstance(b, dict):
            continue
        _flatten_nested_beat_payload(b)
        for line in b.pop("voiceover_lines", []) or []:
            normalized = _normalize_voiceover_line(
                line,
                beat_index=beat_index,
                fallback_id=f"vo{len(root_voiceover_lines) + 1}",
            )
            if normalized:
                root_voiceover_lines.append(normalized)
        if "headline" in b:                              # string / list-of-strings → list of {t}
            b["headline"] = _coerce_headline(b["headline"])
        for key in ("pains", "chips"):                   # renderer prepends ✕/✓ itself → strip any the LLM added
            if isinstance(b.get(key), list):
                b[key] = [_strip_marker(x) for x in b[key]]
        if isinstance(b.get("pos"), str):
            b["pos"] = 150  # headlines sit at top in footage beats (badges/sticker handle the bottom)
        if isinstance(b.get("size"), str):
            b["size"] = _SIZE.get(b["size"].lower(), 74)
        if b.get("blur") is True: b["blur"] = 10
        elif b.get("blur") is False: b.pop("blur", None)
        # footageCaption whose footage IS the content (no product overlay) must stay SHARP, not blurred
        if b.get("type") == "footageCaption" and not b.get("bottle"):
            b["blur"] = 0
        if b.get("dark") is True: b["dark"] = 0.3
        elif b.get("dark") is False: b.pop("dark", None)
        if b.get("stickerTop") is True: b["stickerTop"] = 1480
        # clamp over-long badge rows so they never overflow the 1080 width
        if isinstance(b.get("badges"), list) and len(b["badges"]) > 3:
            b["badges"] = b["badges"][:3]
    if root_voiceover_lines:
        data["voiceover_lines"] = root_voiceover_lines
    return data


def author_native_data(brief: dict, llm_complete: Callable[[str], str]) -> dict:
    """llm_complete(prompt)->str is any structured-text LLM (Pixelle LLMService.complete / Gemini / agent)."""
    data = _extract_json(llm_complete(build_prompt(brief)))
    data.setdefault("brand", brief.get("brand", "BRAND"))
    return normalize_native_data(data)


def review_captions(data: dict, judge=None, product: str = "") -> dict:
    """VN compliance on every on-screen caption: deterministic FLOOR always + SEMANTIC category judge when
    `judge` is supplied (judge(prompt)->str, e.g. make_claude_complete()). judge=None => floor-only."""
    from pixelle_video.services.compliance import check
    texts: list[str] = []
    def walk(x):
        if isinstance(x, str): texts.append(x)
        elif isinstance(x, dict):
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    for b in data.get("beats", []): walk({k: v for k, v in b.items() if k not in ("src", "bgSrc", "vos")})
    spec = {"shots": [{"caption": t} for t in texts], "cta": {}}
    return check(spec, judge=judge, product=product or data.get("product", "") or data.get("brand", ""))


def _lint_captions(data: dict) -> dict:
    """Deterministic FLOOR only (0-token) — used by the editor_edits hot-path auto-revert."""
    return review_captions(data)


def render_from_brief(brief: dict, llm_complete: Callable[[str], str], *, out_path: str,
                      asset_manifest: Optional[dict] = None, fail_on_compliance: bool = True) -> dict:
    data = author_native_data(brief, llm_complete)
    rep = _lint_captions(data)
    if not rep["ok"] and fail_on_compliance:
        raise ValueError("Compliance BLOCKED authored data:\n  " + "\n  ".join(rep["errors"]))
    from pixelle_video.pipelines.native_koc import render_native_sync
    res = render_native_sync(data, out_path=out_path, asset_manifest=asset_manifest)
    res["compliance"] = rep
    res["authored_beats"] = len(data.get("beats", []))
    return res


def make_claude_complete(*, model: str = "claude-opus-4-8", api_key: Optional[str] = None,
                         max_tokens: int = 16000, effort: str = "high", system: Optional[str] = None):
    """Return a sync llm_complete(prompt)->str backed by the **Anthropic Claude API** — the native fit for
    this brain (the commercial-video craft skill is Claude-tuned). Uses the official `anthropic` SDK; the
    key is read from the ANTHROPIC_API_KEY env var by default — NEVER hard-code or commit the key.

        # PowerShell:  $env:ANTHROPIC_API_KEY = "sk-ant-..."   (or `setx` to persist)
        from pixelle_video.pipelines.brief_to_native import make_claude_complete, render_from_brief
        llm = make_claude_complete()                 # reads ANTHROPIC_API_KEY
        render_from_brief(brief, llm, out_path="out/x.mp4", asset_manifest=manifest)

    Default model = Opus 4.8 (best authoring). Cheaper: model="claude-sonnet-4-6" / "claude-haiku-4-5"."""
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)  # api_key=None → SDK reads ANTHROPIC_API_KEY from env

    def complete(prompt: str) -> str:
        msg = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            thinking={"type": "adaptive"},        # Opus 4.8 / Sonnet 4.6: adaptive (NO budget_tokens — 400s)
            output_config={"effort": effort},     # low | medium | high | max
            system=system or SYS,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in msg.content if b.type == "text")
    return complete


def make_llm_complete(core, **kw):
    """Adapt Pixelle's async LLMService into the sync llm_complete(prompt)->str the brain expects.
    LLMService speaks the OpenAI schema; point config.llm.base_url at a Gemini OpenAI-compat endpoint
    + model=gemini-2.0-flash (or any provider) and supply the API key. NO new dependency."""
    import asyncio
    svc = getattr(core, "llm_service", None) or getattr(core, "llm", None)
    if svc is None:
        raise RuntimeError("core has no llm_service / llm")

    def complete(prompt: str) -> str:
        coro = svc(prompt, **kw) if callable(svc) else svc.complete(prompt, **kw)
        try:
            return asyncio.run(coro)
        except RuntimeError:  # already inside a running loop
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(coro)
            finally:
                loop.close()
    return complete

# Usage (Claude — native): llm = make_claude_complete();  render_from_brief(brief, llm, out_path=...)
# Usage (OpenAI-compat):    llm = make_llm_complete(core); render_from_brief(brief, llm, out_path=...)
# In this session the brain was demonstrated with the Agent tool (NativeReel_brain.mp4, 45s, compliance ok).
