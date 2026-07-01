"""
ShotPlanCompiler — turns a hand-light/LLM-authored ContentSpec (TEXT + asset names, NO frame
numbers) into a fully-timed ShotPlan that CommercialFilm renders.

WHY: the #1 bug source today is hand-authored ABSOLUTE-FRAME timing (dur/at/cuts/karaoke s,e).
This compiler makes timing AUDIO-RELATIVE: it ffprobes each VO clip and DERIVES every frame
number (scene durations, narration `at`, transition cuts, flashes, SFX placement, and word-pop
karaoke) from the actual audio. Author a product = write text + list assets → compile → render.

Karaoke aligner is PLUGGABLE:
  - "silence" (default): ffmpeg silencedetect + syllable distribution. Zero deps, no model,
    no license issue, proven on the Velvet v9 build. Good for Vietnamese (monosyllabic).
  - "whisperx": optional forced alignment for sub-100ms word timing (heavier; swap a
    permissively-licensed VN wav2vec2 checkpoint — the default VN model is CC-BY-NC).
Falls back to "silence" automatically if whisperx isn't installed.

ContentSpec shape (what a human/LLM writes — see examples/velvet_contentspec.json):
  { theme:{...}, audio:{bgm}, fps?, size?, publicDir?, karaokeKeywords?,
    shots:[ { kind, src?, grade?, trans?, pills?, numbered?, content?,
              vo?(mp3 filename), vo_text?(spoken text), karaoke?(bool) } ] }
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

FPS_DEFAULT = 30
LEAD = 8       # VO starts LEAD frames after the scene begins
TAIL = 22      # breathing room after VO ends, before the scene cuts
TD = 12        # transition overlap per shot (matches CommercialFilm calculateMetadata)
DEFAULT_KW = "LÔNG|SẠCH|BƯỚC|BIKINI|NHẠY|MỊN|MÀNG|TỎA|SÁNG|ĐAU|RÁT|RẬM|DỊU|DƯỠNG|PHỤC HỒI|SÁNG"


def _probe_dur(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


# ───────── karaoke: silence-aware syllable distribution (from gen_karaoke.py) ─────────
def _speech_segments(path: str, D: float):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-33dB:d=0.09", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    log = r.stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil, si = [], 0
    for s in starts:
        e = ends[si] if si < len(ends) else D
        sil.append((s, e)); si += 1
    speech, cur = [], 0.0
    for (s, e) in sil:
        if s > cur + 0.02:
            speech.append((cur, s))
        cur = max(cur, e)
    if cur < D - 0.02:
        speech.append((cur, D))
    return [(a, b) for (a, b) in speech if b - a > 0.05]


def _karaoke_silence(text: str, mp3: str, at_frame: int, fps: int):
    D = _probe_dur(mp3)
    seg = _speech_segments(mp3, D)
    phs = [p.strip() for p in re.split(r"[,:.!?]+", text) if p.strip()]
    chunks = []  # (text, t0, t1) seconds
    def chunk(words, size=2):
        return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
    if len(seg) == len(phs) and seg:
        for (t0, t1), ph in zip(seg, phs):
            chs = chunk(ph.split())
            wsum = sum(len(c.split()) for c in chs) or 1
            tcur = t0
            for c in chs:
                span = (t1 - t0) * (len(c.split()) / wsum)
                chunks.append((c, tcur, tcur + span)); tcur += span
    else:
        allch = []
        for ph in phs:
            allch += chunk(ph.split())
        ss, se = (seg[0][0], seg[-1][1]) if seg else (0.0, D)
        wsum = sum(len(c.split()) for c in allch) or 1
        tcur = ss
        for c in allch:
            span = (se - ss) * (len(c.split()) / wsum)
            allch_t = (c, tcur, tcur + span)
            chunks.append(allch_t); tcur += span
    return [{"t": c.upper(), "s": round(at_frame + s * fps), "e": round(at_frame + e * fps)}
            for (c, s, e) in chunks]


def _karaoke_whisperx(text, mp3, at_frame, fps, align_model=None):
    """Optional forced alignment. Falls back to silence if whisperx is unavailable."""
    try:
        import whisperx  # noqa
    except Exception:
        return _karaoke_silence(text, mp3, at_frame, fps)
    # Intentionally conservative: real impl would whisperx.load_align_model(language="vi",
    # model_name=align_model) + whisperx.align(known segments). Until a permissive VN
    # wav2vec2 checkpoint is configured (default is CC-BY-NC), use silence to stay shippable.
    return _karaoke_silence(text, mp3, at_frame, fps)


def karaoke_for(text, mp3, at_frame, fps, aligner="silence", align_model=None):
    if aligner == "whisperx":
        return _karaoke_whisperx(text, mp3, at_frame, fps, align_model)
    return _karaoke_silence(text, mp3, at_frame, fps)


# ───────────────────────────── the compiler ─────────────────────────────
def compile_shotplan(spec: dict, aligner: str = "silence") -> dict:
    fps = spec.get("fps", FPS_DEFAULT)
    from pixelle_video.paths import public_dir
    pub = Path(spec.get("publicDir", public_dir()))
    shots_in = spec["shots"]
    n = len(shots_in)

    # 1) scene durations from VO audio
    durs, vo_frames = [], []
    for s in shots_in:
        vf = 0
        if s.get("vo"):
            vf = round(_probe_dur(str(pub / s["vo"])) * fps)
        vo_frames.append(vf)
        if s["kind"] == "ingredients":
            items = (s.get("content") or {}).get("items", [])
            dur = max((max(1, len(items)) - 1) * 66 + 74 + 10, vf + LEAD + TAIL)
        else:
            dur = max(vf + LEAD + TAIL, 96) if vf else 130
        durs.append(int(dur))

    # 2) timeline: absolute starts (TransitionSeries overlaps TD per transition)
    starts = [0] * n
    for i in range(1, n):
        starts[i] = starts[i - 1] + durs[i - 1] - TD
    cuts = [starts[i] for i in range(1, n)]
    flashes = [starts[i] for i, s in enumerate(shots_in) if s["kind"] in ("product", "combo", "cta")]

    # 3) narration + karaoke + SFX, derived
    narration, karaoke, sfx = [], [], []
    for i, s in enumerate(shots_in):
        at = starts[i] + LEAD
        if s.get("vo"):
            narration.append({"src": s["vo"], "at": at})
        if s.get("karaoke") and s.get("vo") and s.get("vo_text"):
            karaoke += karaoke_for(s["vo_text"], str(pub / s["vo"]), at, fps, aligner)
        # per-scene SFX
        st = starts[i]
        if s["kind"] == "footage" and s.get("pills"):
            for j in range(len(s["pills"])):
                sfx.append({"file": "sfx/pop.wav", "at": st + 15 + j * 8, "dur": 12, "vol": 0.15})
        if s["kind"] == "product":
            sfx.append({"file": "sfx/sparkle.wav", "at": st + 4, "dur": 36, "vol": 0.2})
        if s["kind"] == "footage" and s.get("grade") == "glow":
            sfx.append({"file": "sfx/sparkle.wav", "at": st + 8, "dur": 36, "vol": 0.2})
        if s["kind"] == "ingredients":
            items = (s.get("content") or {}).get("items", [])
            for j in range(len(items)):
                sfx.append({"file": "sfx/pop.wav", "at": st + j * 66, "dur": 16, "vol": 0.26})
        if s["kind"] == "combo":
            sfx += [{"file": "sfx/pop.wav", "at": st + 8, "dur": 16, "vol": 0.26},
                    {"file": "sfx/pop.wav", "at": st + 34, "dur": 16, "vol": 0.26}]
        if s["kind"] == "cta":
            sfx += [{"file": "sfx/riser.wav", "at": max(0, st - 32), "dur": 44, "vol": 0.28},
                    {"file": "sfx/impact.wav", "at": st, "dur": 20, "vol": 0.32},
                    {"file": "sfx/sparkle.wav", "at": st + 4, "dur": 42, "vol": 0.3}]

    # 4) emit ShotPlan (field-for-field == commercialFilmSchema)
    out_shots = []
    for i, s in enumerate(shots_in):
        o = {"kind": s["kind"], "dur": durs[i]}
        if i < n - 1:
            o["td"] = TD
        for k in ("src", "grade", "pills", "numbered", "trans", "content"):
            if k in s and s[k] is not None:
                o[k] = s[k]
        out_shots.append(o)

    return {
        "theme": spec["theme"],
        "shots": out_shots,
        "audio": {
            "narrationLines": narration,
            "bgm": spec.get("audio", {}).get("bgm", "bgm.mp3"),
            "bgmVol": spec.get("audio", {}).get("bgmVol", 1),
            "cuts": cuts,
            "flashes": flashes,
            "sfx": sfx,
            "karaokeKeywords": spec.get("karaokeKeywords", DEFAULT_KW),
            "karaoke": karaoke,
        },
        "fps": fps,
        "size": spec.get("size", [1080, 1920]),
    }


if __name__ == "__main__":
    spec_path = sys.argv[1] if len(sys.argv) > 1 else None
    out_path = sys.argv[2] if len(sys.argv) > 2 else None
    aligner = sys.argv[3] if len(sys.argv) > 3 else "silence"
    if not spec_path:
        print("usage: shotplan_compiler.py <contentspec.json> <out_shotplan.json> [silence|whisperx]")
        sys.exit(1)
    spec = json.load(open(spec_path, encoding="utf-8"))
    plan = compile_shotplan(spec, aligner=aligner)
    total = sum(s["dur"] for s in plan["shots"]) - TD * (len(plan["shots"]) - 1)
    if out_path:
        json.dump(plan, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"COMPILED: {len(plan['shots'])} shots, {len(plan['audio']['karaoke'])} karaoke chunks, "
          f"{len(plan['audio']['sfx'])} sfx, total {total}f ({total/plan['fps']:.1f}s)")
    if out_path:
        print(f"WROTE {out_path}")
