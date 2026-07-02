"""
plan_to_native — PRODUCTION adapter: ADAS VideoPlan → NativeReel data dict (audit C-H5: the video_plan domain
optimized a format no renderer accepted; the only adapter lived in a session scratchpad).

VideoPlan (abstract): shots[{role, caption, seconds, transition_in, asset_ref}] + cta{text}
NativeReel (concrete): beats[{type, dur(frames), src, headline/…, transitionIn}] + theme/bottle/logo/bgm

Pure deterministic mapping — no render, no LLM, no I/O. The PLAN is data (safe); only model-generated CODE stays
in the ADAS sandbox. Role mapping: opening→footageCaption(bottle hero) · benefit/proof/ingredient/…→footageCaption
· trust→trust beat · cta→cta beat. Captions are NFC-normalized, sales tails after "—" trimmed, wrapped ≤3 lines.

    plan_to_native(plan, *, theme, bottle, brand="", logo=None, bgm="bgm.mp3",
                   asset_map=None, default_src="", fps=30, trust_kwargs=None, cta_pills=None) -> dict
"""
from __future__ import annotations

import unicodedata
from typing import Optional

MIN_BEAT_FRAMES = 66            # engine floor — a beat shorter than ~2.2s can't land its own animation
MAX_HEADLINE_LINES = 3
WRAP_CHARS = 20


def _nfc(s) -> str:
    return unicodedata.normalize("NFC", str(s or ""))


def _core(cap: str) -> str:
    """Editorial restraint: drop the sales tail after an em-dash/hyphen clause, trim trailing punctuation."""
    return _nfc(cap).split("—")[0].split(" - ")[0].strip().rstrip(",.!?;:")


def _wrap_headline(cap: str) -> list:
    words = _core(cap).split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > WRAP_CHARS:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    lines = lines[:MAX_HEADLINE_LINES] or [_core(cap)]
    return [{"t": _nfc(ln), **({"hot": True} if i == 0 else {})} for i, ln in enumerate(lines)]


def plan_to_native(plan: dict, *, theme: dict, bottle: str, brand: str = "", logo: Optional[str] = None,
                   bgm: str = "bgm.mp3", asset_map: Optional[dict] = None, default_src: str = "",
                   fps: int = 30, trust_kwargs: Optional[dict] = None, cta_pills: Optional[list] = None) -> dict:
    asset_map = asset_map or {}
    shots = (plan or {}).get("shots") or []
    cta_text = _nfc(((plan or {}).get("cta") or {}).get("text", "")) or "Mua ngay"

    beats: list[dict] = []
    for shot in shots:
        role = str(shot.get("role", "")).lower()
        cap = _nfc(shot.get("caption", ""))
        dur = max(MIN_BEAT_FRAMES, round(float(shot.get("seconds", 0)) * fps))
        tin = shot.get("transition_in") or "dissolve"
        src = asset_map.get(str(shot.get("asset_ref", "")).strip(), default_src)

        if "cta" in role:
            beats.append({"type": "cta", "dur": dur, "transitionIn": tin,
                          "topSticker": "Ưu đãi hôm nay", "urgency": _core(cap), "button": cta_text,
                          "pills": list(cta_pills or ["Chính hãng", "Freeship"]),
                          "bottleH": 600, "bottleYoff": -300, **({"bgSrc": src} if src else {})})
        elif "trust" in role:
            beats.append({"type": "trust", "dur": dur, "transitionIn": tin,
                          "stickerText": "Cam kết", "cardTitle": brand or "CHÍNH HÃNG", "cardSub": cap,
                          **(trust_kwargs or {})})
        else:   # opening / benefit / proof / ingredient / usage / … → footage + headline
            b = {"type": "footageCaption", "dur": dur, "transitionIn": tin, "src": src,
                 "headline": _wrap_headline(cap), "pos": 140, "size": 62, "dark": 0.26}
            if "opening" in role or "hook" in role:
                b.update({"bottle": True, "bottleH": 980, "bottleYoff": 24, "blur": 8})
            beats.append(b)

    data = {"brand": brand, "bottle": bottle, "bgm": bgm, "theme": theme, "beats": beats}
    if logo:
        data["logo"] = logo
    return data
