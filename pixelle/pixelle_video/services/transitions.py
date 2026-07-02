"""
transitions — reasoned transition SELECTION for NativeReel (P1 of the adaptive-design engine).

Replaces the hardcoded single crossfade (`OV=12` applied identically to every junction) with a CONTENT-ADAPTIVE
choice: transition type + duration + easing are picked from a decision table keyed on the RELATIONSHIP between
the two adjacent beats, their ENERGY, and the NARRATIVE POSITION — grounded in the design skills (video-stitching
decision tree: same-scene→cut, topic-change→dissolve, section-break→fade-through-black) + VibeFrame transitions.md
(energy×mood×position lookup). This is the deterministic PRIMITIVE + selection-rules layer; the art-director agent
(P2) may OVERRIDE any junction via `transitionIn`. It is NOT a single frozen constant — output varies by content.

    select_transition(prev, nxt, index, total) -> {"type", "dur", "easing"}   # transition INTO nxt
    plan_transitions(beats) -> [ {type,dur,easing}, ... ]                       # one per beat (index 0 = opening)
"""
from __future__ import annotations

# PRIMITIVE vocabulary the engine can render (P1 subset; extend as the engine grows)
TRANSITIONS = ("cut", "dissolve", "fade_black", "wipe", "slide", "zoom", "whip")
EASINGS = ("linear", "in_cubic", "out_cubic", "in_out_cubic", "out_back")

_DUR = {"fast": 8, "medium": 14, "slow": 22}     # frames @30 by pacing tier
_SECTION = {"trust", "cta"}                       # roles marking a MAJOR section / tone shift → fade through black
_HIGH = {"cta", "pain", "painList"}               # inherently high-energy roles (painList = REAL NativeReel type)


def _role(b) -> str:
    return (b or {}).get("role") or (b or {}).get("type") or ""


def _energy(b) -> str:
    e = (b or {}).get("energy")
    if e in ("calm", "medium", "high"):
        return e
    r = _role(b)
    if r in _HIGH:
        return "high"
    if r in ("hero", "footageCaption", "trust"):
        return "calm"
    return "medium"


def select_transition(prev: dict, nxt: dict, index: int, total: int) -> dict:
    """Choose the transition INTO `nxt` at the prev→nxt junction. `index` = nxt's 0-based position."""
    # 1) explicit author/agent override wins (the P2 composer sets transitionIn)
    if isinstance(nxt, dict) and nxt.get("transitionIn") in TRANSITIONS:
        return {"type": nxt["transitionIn"],
                "dur": int(nxt.get("transitionDur") or _DUR["medium"]),
                "easing": nxt.get("transitionEase") if nxt.get("transitionEase") in EASINGS else "out_cubic"}

    # 2) opening: reveal from black
    if index == 0:
        return {"type": "fade_black", "dur": _DUR["medium"], "easing": "out_cubic"}

    prev_role, next_role = _role(prev), _role(nxt)
    energy = _energy(nxt)
    pace = "fast" if energy == "high" else "slow" if energy == "calm" else "medium"

    # 3) major section / tone shift → fade through black
    if next_role in _SECTION and prev_role not in _SECTION:
        return {"type": "fade_black", "dur": _DUR["slow"], "easing": "in_out_cubic"}
    # 4) same role family (continuation) → hard cut (most invisible/professional)
    if prev_role and prev_role == next_role:
        return {"type": "cut", "dur": 0, "easing": "linear"}
    # 5) high-energy topic change → snappy zoom
    if energy == "high":
        return {"type": "zoom", "dur": _DUR["fast"], "easing": "out_back"}
    # 6) default topic change → dissolve, paced by energy
    return {"type": "dissolve", "dur": _DUR[pace], "easing": "out_cubic"}


def plan_transitions(beats: list) -> list:
    """Transition INTO each beat (index 0 = opening from black). Returns a list aligned 1:1 to beats."""
    return [select_transition(beats[i - 1] if i > 0 else None, b, i, len(beats)) for i, b in enumerate(beats)]


def apply_transitions(data: dict) -> int:
    """WIRE the selector into a NativeReel data dict: fill `transitionIn` on every junction (beats[1:]) that the
    author/agent didn't set. Beat 0 is left alone (the engine hard-cuts the opening). Explicit values win
    (select_transition honours them, so re-applying is a no-op). Returns how many junctions were filled."""
    beats = (data or {}).get("beats") or []
    filled = 0
    for i in range(1, len(beats)):
        b = beats[i]
        if not isinstance(b, dict) or b.get("transitionIn") in TRANSITIONS:
            continue
        b["transitionIn"] = select_transition(beats[i - 1], b, i, len(beats))["type"]
        filled += 1
    return filled
