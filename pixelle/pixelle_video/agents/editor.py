"""
editor — the EDITOR AGENT orchestrator (Track 2). Deterministic-first, ≤1 vision pass, fail-closed on compliance.

Why this shape (per the design critic, which we endorsed over the cap-3 vision loop):
- check_render_rules needs only the data + asset files + VO ffprobe — NO rendered MP4. So the deterministic
  fix loop (auto_patch) converges PRE-render: 0 renders, 0 tokens, fully auditable. This is the 80%.
- We RENDER once after convergence, measure audio + filmstrip, and ONLY THEN (optionally) spend exactly ONE
  Opus vision call for taste, apply its whitelisted+relinted edits, and render at most once more. Hard cap.
- Compliance is fail-CLOSED throughout; layout/taste is fail-OPEN (warn, ship with the warning surfaced).

API:
  converge_deterministic(data, public_dir=None)            -> (data, log, report)     # no render
  finalize(data, out_path=..., allow_llm_pass=False, ...)  -> result                  # render(s) + QA + (vision)
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Optional


def converge_deterministic(data: dict, *, public_dir: Optional[str] = None, max_passes: int = 4):
    """Run check_render_rules → auto_patch until no findings remain or no progress. NO render, NO tokens."""
    from pixelle_video.services.qa import check_render_rules
    from pixelle_video.services.auto_patch import apply_render_fixes
    from pixelle_video.pipelines.brief_to_native import normalize_native_data

    data = normalize_native_data(deepcopy(data))
    log: list[dict] = []
    rep = check_render_rules(data, public_dir) if public_dir else check_render_rules(data)
    for p in range(max_passes):
        finds = rep.get("findings", [])
        if not finds:
            break
        data, applied, residual = apply_render_fixes(data, finds)
        log.append({"pass": p, "applied": applied, "residual_kinds": [r.get("kind") for r in residual]})
        if not applied:                     # nothing mechanical left to do (e.g. only asset_missing)
            break
        rep = check_render_rules(data, public_dir) if public_dir else check_render_rules(data)
    return data, log, rep


def _qa_after(out: str, beats: list, public_dir: Optional[str]):
    from pixelle_video.services.qa import verify_audio, beat_filmstrip, check_render_rules
    strip = beat_filmstrip(out, beats, str(Path(out).with_suffix("")) + "_qa.png")
    audio = verify_audio(out)
    return audio, strip


def finalize(data: dict, *, out_path: str, public_dir: Optional[str] = None, service: Any = None,
             asset_manifest: Optional[dict] = None, allow_llm_pass: bool = False,
             llm_vision=None, api_key: Optional[str] = None, max_deter_passes: int = 4) -> dict:
    """Full editor pass: converge deterministically (pre-render) → render → QA → optional 1 vision pass → re-render."""
    from pixelle_video.services.qa import check_render_rules, verify_audio, beat_filmstrip
    from pixelle_video.pipelines.brief_to_native import review_captions, make_claude_complete
    from pixelle_video.pipelines.native_koc import render_native_sync

    log: list[dict] = []

    # 1) DETERMINISTIC convergence (no render, no tokens)
    data, deter_log, rep = converge_deterministic(data, public_dir=public_dir, max_passes=max_deter_passes)
    if deter_log:
        log.append({"stage": "auto_patch", "passes": deter_log})

    # 1b) TRANSITION authoring (adaptive-design P1 wiring) — fill every junction the author/agent left unset,
    #     so no video ships with the old uniform default-dissolve. Explicit transitionIn values win.
    from pixelle_video.services.transitions import apply_transitions
    n_trans = apply_transitions(data)
    if n_trans:
        log.append({"stage": "transitions", "authored_junctions": n_trans,
                    "plan": [b.get("transitionIn") for b in data.get("beats", [])]})

    # 2) compliance — FLOOR always + SEMANTIC category judge when a key is available (fail CLOSED)
    judge = None
    if api_key:
        try:
            judge = make_claude_complete(api_key=api_key)   # degrade to floor-only if SDK/key missing
        except Exception as _e:
            log.append({"stage": "compliance", "note": f"semantic judge unavailable ({_e}); floor-only"})
    comp = review_captions(data, judge=judge)
    if comp.get("semantic_attempted") and comp.get("semantic_parsed") is False:
        log.append({"stage": "compliance", "note": "semantic judge unavailable/unparseable — floor-only this run"})
    if not comp.get("ok"):
        return {"video_segment_path": None, "data": data, "accepted": False,
                "compliance": comp, "render_rules": rep, "reasoning_log": log,
                "error": "compliance blocked before render"}

    # 3) RENDER once
    res = render_native_sync(data, out_path=out_path, service=service, asset_manifest=asset_manifest)
    out = res["video_segment_path"]
    strip = beat_filmstrip(out, data.get("beats", []), str(Path(out).with_suffix("")) + "_qa.png")
    audio = verify_audio(out)

    # 4) OPTIONAL one vision taste pass
    vision = None
    if allow_llm_pass:
        if llm_vision is None:
            from pixelle_video.agents.editor_critic import make_claude_vision
            llm_vision = make_claude_vision(api_key=api_key)   # api_key=None → SDK reads ANTHROPIC_API_KEY
        from pixelle_video.agents.editor_critic import vision_patch_once
        data2, vision = vision_patch_once(data, out, rep, audio, llm_vision)   # pass VIDEO → critic samples hi-res per-beat frames
        if vision and vision.get("applied"):
            log.append({"stage": "vision_patch", "score": vision.get("score"), "applied": vision["applied"]})
            data = data2
            # audit C-M2: a vision copy-edit only re-passed the FLOOR inside editor_edits — re-run the FULL
            # compliance review (floor + semantic judge) on the edited data so `accepted` reflects reality.
            comp = review_captions(data, judge=judge)
            if not comp.get("ok"):
                log.append({"stage": "compliance", "note": "post-vision re-check FAILED — video not accepted"})
            res = render_native_sync(data, out_path=out_path, service=service, asset_manifest=asset_manifest)
            out = res["video_segment_path"]
            strip = beat_filmstrip(out, data.get("beats", []), str(Path(out).with_suffix("")) + "_qa.png")
            audio = verify_audio(out)
            rep = check_render_rules(data, public_dir) if public_dir else check_render_rules(data)
        elif vision:
            log.append({"stage": "vision_patch", "score": vision.get("score"),
                        "applied": [], "note": "no edits applied", "rejected": vision.get("rejected")})

    # 5) TASTE floor (video-taste anti-slop) on the FINAL data — deterministic; HARD issues (foreign script / <30s)
    #    block acceptance. Semantic/vision taste is the optional pass above (editor_critic). No tokens here.
    from pixelle_video.services.taste_critic import review_taste
    taste = review_taste(data)
    if taste["issues"]:
        log.append({"stage": "taste", "ok": taste["ok"], "score": taste["score"],
                    "issues": [f"{i['severity']}:{i['code']}" for i in taste["issues"]]})

    accepted = (rep.get("hard_count", 0) == 0) and bool(audio.get("audio_ok")) \
        and bool(comp.get("ok")) and bool(taste["ok"])
    return {
        "video_segment_path": out, "data": data, "duration": res.get("duration"),
        "accepted": accepted, "render_rules": rep, "audio": audio, "filmstrip": strip,
        "compliance": comp, "taste": taste, "vision": vision, "reasoning_log": log,
        "residual_warnings": rep.get("warnings", []),
    }
