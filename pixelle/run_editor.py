r"""
run_editor — DEMO the Editor Agent (Track 2) end-to-end on the already-authored Aloe data:
    load data → editor.finalize (deterministic converge → render → ≤1 vision taste pass → re-render) → QA report.

Reuses aloe_brain_authored.json (NO new authoring call). The vision pass reads the key from env ANTHROPIC_API_KEY
(or env ANTHROPIC_API_KEY). Run with --no-vision to do the deterministic+render path only (0 token).
"""
from __future__ import annotations
import os, sys, json
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def _data_path() -> Path:
    """--data <file.json> chọn data khác (mặc định: aloe_brain_authored.json). Audit A-H3: cờ cũ
    `--from-json` không tồn tại ở đây (nó là của run_aloe_brain.py) — docs đã được sửa tương ứng."""
    argv = sys.argv
    if "--data" in argv:
        i = argv.index("--data")
        if i + 1 < len(argv):
            return Path(argv[i + 1]).resolve()
        raise SystemExit("✗ --data cần kèm đường dẫn file .json")
    return ROOT / "aloe_brain_authored.json"


DATA   = _data_path()
from pixelle_video.paths import out_dir as _out_dir, public_dir as _public_dir
from pathlib import Path as _P
OUT    = str(_P(_out_dir()) / ("NativeReel_aloe_edited.mp4" if DATA.name == "aloe_brain_authored.json"
                               else f"NativeReel_{DATA.stem}_edited.mp4"))
PUBLIC = _public_dir()


def resolve_key():
    k = os.environ.get("ANTHROPIC_API_KEY")
    if k and k.strip():
        return k.strip()
    cands = []
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        cands.append(Path(sys.argv[1]))
    kf = os.environ.get("KOC_KEYFILE")
    if kf:
        cands.append(Path(kf))
    cands.append(Path.home() / ".anthropic_key")
    for p in cands:
        try:
            if p.exists():
                v = p.read_text(encoding="utf-8-sig").strip().strip('"').strip("'").strip()
                if v:
                    return v
        except Exception:
            pass
    return None


def main() -> int:
    vision = "--no-vision" not in sys.argv
    key = resolve_key() if vision else None
    if vision and not key:
        print("✗ Cần key cho vision pass (đặt biến môi trường ANTHROPIC_API_KEY) — hoặc chạy với --no-vision.")
        return 2

    from pixelle_video.agents.editor import finalize
    data = json.load(open(DATA, encoding="utf-8"))
    print("== EDITOR AGENT: deterministic converge → render → %s ==" % ("+1 vision taste pass" if vision else "no vision"))

    res = finalize(data, out_path=OUT, public_dir=PUBLIC, allow_llm_pass=vision, api_key=key)

    print("\nMP4       :", res.get("video_segment_path"))
    print("duration  :", res.get("duration"), "s")
    print("accepted  :", res.get("accepted"))
    rr = res.get("render_rules", {})
    print("layout    : hard=%s  total_warnings=%d" % (rr.get("hard_count"), len(rr.get("warnings", []))))
    au = res.get("audio", {})
    print("audio     : sr=%s mean=%sdB peak=%sdB clip=%s ok=%s" % (
        au.get("sample_rate"), au.get("mean_dbfs"), au.get("peak_dbfs"), au.get("clipping"), au.get("audio_ok")))
    print("filmstrip :", res.get("filmstrip"))

    print("\nREASONING LOG (mỗi bước editor làm):")
    for step in res.get("reasoning_log", []):
        print("   ·", json.dumps(step, ensure_ascii=False)[:400])

    v = res.get("vision")
    if v:
        print("\nVISION (gu thẩm mỹ): score=%s  pass=%s" % (v.get("score"), v.get("pass")))
        for iss in (v.get("issues") or [])[:8]:
            print("   • beat", iss.get("beat"), ":", iss.get("note"))
        if v.get("applied"):
            print("   ✓ edits áp dụng:", v.get("applied"))
        if v.get("rejected"):
            print("   ✗ edits bị từ chối:", v.get("rejected"))
        if v.get("error"):
            print("   ⚠ vision error:", v.get("error"), "| raw:", (v.get("raw") or "")[:200])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
