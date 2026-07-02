"""
qa — pre-render LAYOUT rules + post-render AUDIO verification for the native-KOC pipeline.

From the 3-repo integration analysis (video-use Hard Rules + moviepy SRT/audio IDEAS, implemented with the
ffmpeg we already ship — NO moviepy/whisperx dependency):
  • check_render_rules(native_data)  — fail-OPEN static lint on a NativeReel data dict. Catches the EXACT bugs
    that caused re-renders today (sticker overlapping the bottle cap, VO longer than its beat, >3 badges,
    over-long headline, missing asset) BEFORE the expensive render. Kept SEPARATE from compliance.py
    (which is fail-CLOSED legal) — layout issues WARN, never block.
  • verify_audio(mp4) — proves the final muxed track is actually there + sane (the thing a human can't eyeball
    and the agent can't hear): has_audio, mean/peak dBFS, clipping, silent_ratio. Pure ffmpeg.

Self-test: `python -m pixelle_video.services.qa [optional_mp4]` runs both with deliberately-broken inputs.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
from pathlib import Path
from typing import Any, Optional

CANVAS_H = 1920
CENTER = CANVAS_H / 2  # AnimatedBottle is centred then translated by yoff
from pixelle_video.paths import public_dir
DEFAULT_PUBLIC = public_dir()

# top sticker baseline y per beat type (matches NativeReel.tsx)
_TOP_STICKER_Y = {"productChips": 170, "trust": 128, "cta": 128, "footageCaption": 150}


def _ffprobe_frames(path: str, fps: int = 30) -> Optional[int]:
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", path], capture_output=True, text=True)
        return round(float(r.stdout.strip()) * fps)
    except Exception:
        return None


def check_render_rules(data: dict, public_dir: str = DEFAULT_PUBLIC, fps: int = 30) -> dict:
    """Fail-OPEN: returns {ok, warnings[], findings[], hard_count}. ok=False = 'review before render', NEVER raises.
    findings[] are STRUCTURED ({beat, type, kind, hard, ...fix-params}) so auto_patch can fix deterministically
    without parsing the human strings. hard=True => production-correctness (gate); hard=False => taste/soft."""
    warns: list[str] = []
    finds: list[dict] = []
    info: list[str] = []           # non-blocking alerts (near-miss assets) — doesn't affect ok/hard_count
    pub = Path(public_dir)
    beats = data.get("beats", [])

    def add(msg: str, finding: Optional[dict] = None):
        warns.append(msg)
        if finding is not None:
            finds.append(finding)

    def asset_ok(name: str) -> bool:
        return bool(name) and (pub / name).exists()

    # global assets
    for key in ("bottle", "bgm"):
        if data.get(key) and not asset_ok(data[key]):
            add(f"[asset] missing {key}: {data.get(key)}",
                {"beat": -1, "type": "_global", "kind": "asset_missing", "hard": True, "field": key, "name": data.get(key)})

    for i, b in enumerate(beats):
        bt = b.get("type", "?")
        tag = f"beat#{i}({bt})"
        # 1) footage / bg / combo srcs exist
        for k in ("src", "bgSrc"):
            if b.get(k) and not asset_ok(b[k]):
                add(f"[asset] {tag} missing {k}: {b[k]}",
                    {"beat": i, "type": bt, "kind": "asset_missing", "hard": True, "field": k, "name": b[k]})
        for bo in b.get("bottles", []) or []:
            if not asset_ok(bo.get("src", "")):
                add(f"[asset] {tag} missing combo bottle: {bo.get('src')}",
                    {"beat": i, "type": bt, "kind": "asset_missing", "hard": True, "field": "bottles", "name": bo.get("src")})

        # 2) VO must fit inside the beat (offset + vo_frames <= dur)  — the "VO past beat" bug
        dur = b.get("dur", 0)
        for vo in b.get("vos", []) or []:
            src = vo.get("src", ""); off = vo.get("offset", 0)
            if not asset_ok(src):
                add(f"[asset] {tag} missing VO: {src}",
                    {"beat": i, "type": bt, "kind": "asset_missing", "hard": True, "field": "vos", "name": src})
                continue
            vf = _ffprobe_frames(str(pub / src), fps)
            if vf is not None and off + vf > dur:
                add(f"[timing] {tag} VO '{src}' overruns beat by {off + vf - dur}f (vo={vf}f+off{off} > dur={dur})",
                    {"beat": i, "type": bt, "kind": "vo_overrun", "hard": True,
                     "overrun": int(off + vf - dur), "min_dur": int(off + vf)})

        # 2b) long SILENT beat — a >=8s stretch with no VO reads as dead air over quiet bgm (audit: the velvet
        #     ingredientMacros port shipped 9 mute seconds and no gate noticed). Soft: taste, not correctness.
        if dur >= 8 * fps and not (b.get("vos") or []):
            add(f"[audio] {tag} runs {round(dur / fps, 1)}s with NO VO — long silent stretch (add vos or shorten)",
                {"beat": i, "type": bt, "kind": "silent_beat", "hard": False, "dur": int(dur)})

        # 3) top sticker overlapping the bottle cap  — the "crop sai / sticker đè nắp" bug
        has_top_sticker = (
            (bt == "footageCaption" and b.get("stickerText") and (b.get("stickerTop", 1480) < 400))
            or (bt == "productChips" and b.get("stickerText"))
            or (bt == "trust" and b.get("stickerText"))
            or (bt == "cta" and b.get("topSticker"))
        )
        bH = b.get("bottleH"); has_bottle = (b.get("bottle") or bH or bt in ("productChips", "trust", "cta", "valueCards"))
        if has_top_sticker and has_bottle and bH:
            yoff = b.get("bottleYoff", 0)
            cap_top = CENTER + yoff - bH / 2
            sticker_top = _TOP_STICKER_Y.get(bt, 150)
            sticker_bottom = sticker_top + 86  # sticker height + breathing room
            if cap_top < sticker_bottom + 100:  # need clear gap; serum/aloe bug had ~66px and looked overlapped
                need = int(math.ceil((sticker_bottom + 100) - cap_top))  # push bottle DOWN: yoff += need
                add(f"[layout] {tag} top sticker (bottom~{sticker_bottom}) overlaps bottle cap (top~{int(cap_top)}); raise bottleYoff",
                    {"beat": i, "type": bt, "kind": "sticker_overlap", "hard": True, "yoff_delta": need, "cur_yoff": yoff})

        # 4) bottle prominence — secondary beats shouldn't have a tiny bottle
        if bH and bH < 420 and bt != "footageCaption":
            add(f"[layout] {tag} bottleH={bH} is small (<420) — product may read as tiny",
                {"beat": i, "type": bt, "kind": "bottle_tiny", "hard": False, "cur_bottleH": int(bH), "set_bottleH": max(int(bH), 500)})

        # 5) badges / headline overflow width
        if isinstance(b.get("badges"), list) and len(b["badges"]) > 3:
            add(f"[layout] {tag} {len(b['badges'])} badges (>3) may overflow the 1080 width",
                {"beat": i, "type": bt, "kind": "badges_overflow", "hard": True, "keep": 3})
        hl = b.get("headline")
        hl = [hl] if isinstance(hl, str) else (hl or [])   # fail-OPEN: tolerate str OR list-of-str/dict
        for li, ln in enumerate(hl):
            t = ln.get("t", "") if isinstance(ln, dict) else (ln if isinstance(ln, str) else "")
            if len(t) > 20 and (b.get("size", 80) >= 70):
                add(f"[layout] {tag} headline line '{t}' ({len(t)} chars) may overflow at size {b.get('size', 80)}",
                    {"beat": i, "type": bt, "kind": "headline_overflow", "hard": False, "line": li, "chars": len(t), "cur_size": b.get("size", 80)})

    # near-miss asset ambiguity (alo_X vs aloe_X BOTH present) — the wrong-but-present swap asset_ok()
    # existence-checks cannot catch. INFO channel only (non-blocking). Real fix = delete the orphan variant.
    ref: set = set()
    for gk in ("bottle", "bgm"):
        if data.get(gk):
            ref.add(data[gk])
    for b in beats:
        for k in ("src", "bgSrc"):
            if b.get(k):
                ref.add(b[k])
        for vo in b.get("vos", []) or []:
            if vo.get("src"):
                ref.add(vo["src"])
        for bo in b.get("bottles", []) or []:
            if bo.get("src"):
                ref.add(bo["src"])
    for name in sorted(ref):
        m = re.match(r"^(alo|aloe)_(.+)$", name)
        if not m:
            continue
        sib = ("aloe" if m.group(1) == "alo" else "alo") + "_" + m.group(2)
        if sib != name and (pub / name).exists() and (pub / sib).exists():
            info.append(f"[ambiguous] '{name}' wired, but sibling '{sib}' also exists in public/ — verify the right clip")

    return {"ok": len(warns) == 0, "warnings": warns, "findings": finds,
            "hard_count": sum(1 for fnd in finds if fnd.get("hard")), "info": info}


def _ff_null(args: list[str]) -> str:
    """run ffmpeg to null and return combined stderr (where -af stats print)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", *args, "-f", "null", os.devnull],
                       capture_output=True, text=True)
    return r.stderr


def verify_audio(video: str, silence_db: int = -50, total_frames_fps: int = 30) -> dict:
    """Verify the FINAL muxed audio track: presence, levels, clipping, silence ratio. Pure ffmpeg."""
    # has audio stream?
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                         "stream=codec_name,sample_rate", "-of", "csv=p=0", video],
                        capture_output=True, text=True)
    has_audio = bool(pr.stdout.strip())
    out: dict[str, Any] = {"has_audio": has_audio}
    if not has_audio:
        return {**out, "peak_dbfs": None, "mean_dbfs": None, "clipping": None, "silent_ratio": None}
    out["sample_rate"] = pr.stdout.strip().split(",")[-1]
    dur = 0.0
    try:
        dr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "csv=p=0", video], capture_output=True, text=True)
        dur = float(dr.stdout.strip())
    except Exception:
        pass
    # levels via volumedetect
    vd = _ff_null(["-i", video, "-af", "volumedetect"])
    mean = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?) dB", vd)
    peak = re.search(r"max_volume:\s*(-?\d+(?:\.\d+)?) dB", vd)
    out["mean_dbfs"] = float(mean.group(1)) if mean else None
    out["peak_dbfs"] = float(peak.group(1)) if peak else None
    out["clipping"] = (out["peak_dbfs"] is not None and out["peak_dbfs"] > -0.5)
    # silence ratio via silencedetect
    sd = _ff_null(["-i", video, "-af", f"silencedetect=n={silence_db}dB:d=0.4"])
    sil = sum(float(x) for x in re.findall(r"silence_duration:\s*(\d+(?:\.\d+)?)", sd))
    out["silent_ratio"] = round(sil / dur, 3) if dur else None
    out["duration"] = round(dur, 2)
    # verdict heuristic
    out["audio_ok"] = bool(has_audio and out["mean_dbfs"] is not None and -30 <= out["mean_dbfs"] <= -8
                           and not out["clipping"] and (out["silent_ratio"] or 0) < 0.5)
    return out


def beat_filmstrip(video: str, beats: list, out_png: str, cols: int = 3, fps: int = 30) -> str:
    """video-use's pre-flight visual probe: 1 frame sampled mid-each-beat → labelled contact sheet for a
    vision model (or human) to OK before publishing. Works on the rendered MP4 (post-render QA artifact)."""
    acc = 0; mids = []
    for b in beats:
        d = b.get("dur", 0); mids.append(acc + d // 2); acc += d
    tmp = Path(out_png).with_suffix(""); tmp = tmp.parent / (tmp.name + "_frames"); tmp.mkdir(parents=True, exist_ok=True)
    jpgs = []
    for i, fr in enumerate(mids):
        jp = tmp / f"{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-ss", str(round(fr / fps, 3)),
                        "-i", video, "-frames:v", "1", str(jp)], capture_output=True)
        if jp.exists():
            jpgs.append(str(jp))
    if not jpgs:
        return ""
    n = len(jpgs); rows = (n + cols - 1) // cols
    ins = sum((["-i", j] for j in jpgs), [])
    lab = "".join(f"[{i}:v]scale=360:640[v{i}];" for i in range(n))
    layout = "|".join(f"{(i % cols) * 360}_{(i // cols) * 640}" for i in range(n))
    vr = "".join(f"[v{i}]" for i in range(n))
    fc = f"{lab}{vr}xstack=inputs={n}:layout={layout}[o]" if n > 1 else f"{lab}[v0]copy[o]"
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", *ins,
                    "-filter_complex", fc, "-map", "[o]", "-frames:v", "1", out_png], capture_output=True)
    return out_png if Path(out_png).exists() else ""


def beat_frames_hires(video: str, beats: list, out_dir: str, width: int = 820, fps: int = 30) -> list:
    """Per-beat mid-frame at HIGH res (each downscaled to `width`px wide), returned as SEPARATE image files.

    The 'filmstrip blindness' fix: a vision model auto-downscales any single image to ~1568px on the long edge,
    so a 6-up contact sheet loses the 7px colored borders / small icons / glass-shadows that ARE the craft — and
    the critic then scores them as 'flat white pills'. Sending each beat as its OWN ~820px image keeps that detail
    within the model's per-image budget. Mid-beat sampling (same as beat_filmstrip) → still can't judge transitions.
    """
    acc = 0; mids = []
    for b in beats:
        d = b.get("dur", 0); mids.append(acc + d // 2); acc += d
    od = Path(out_dir); od.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for i, fr in enumerate(mids):
        pp = od / f"hb{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-ss", str(round(fr / fps, 3)),
                        "-i", video, "-frames:v", "1", "-vf", f"scale={width}:-1:flags=lanczos", "-q:v", "2", str(pp)],
                       capture_output=True)
        if pp.exists():
            paths.append(str(pp))
    return paths


# ── self-test (proves both, with deliberately-broken inputs) ──
if __name__ == "__main__":
    import sys
    try:
        from pixelle_video.pipelines.native_koc import ALOE
    except Exception:
        ALOE = json.load(open(Path(__file__).resolve().parents[2] / "remotion-composer" / "src" / "data" / "aloeData.json", encoding="utf-8")) if False else {"beats": []}

    print("=== render_rules: CLEAN aloe data ===")
    rep = check_render_rules(ALOE)
    print("ok=%s warnings=%d" % (rep["ok"], len(rep["warnings"])))
    for w in rep["warnings"]:
        print("  -", w)

    print("\n=== render_rules: BROKEN data (sticker-on-cap + 5 badges + VO-overrun) ===")
    import copy
    bad = copy.deepcopy(ALOE)
    if bad.get("beats"):
        bad["beats"][0]["badges"] = ["A", "B", "C", "D", "E"]            # >3
        for b in bad["beats"]:
            if b.get("type") == "trust":
                b["bottleYoff"] = -460; b["bottleH"] = 900                # cap pushed UP under the sticker
            if b.get("type") == "cta":
                b["dur"] = 40                                            # VO will overrun
    rep2 = check_render_rules(bad)
    print("ok=%s warnings=%d (expect >0, must NOT raise)" % (rep2["ok"], len(rep2["warnings"])))
    for w in rep2["warnings"]:
        print("  -", w)

    if len(sys.argv) > 1:
        print("\n=== verify_audio:", sys.argv[1], "===")
        print(json.dumps(verify_audio(sys.argv[1]), ensure_ascii=False, indent=1))
    print("\nDONE")
