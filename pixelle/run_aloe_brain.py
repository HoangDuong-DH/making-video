r"""
run_aloe_brain — DEMO Phase-2 brain end-to-end on the Aloe product:
    ProductBrief ─(Claude Opus 4.8 authors)→ NativeReel data dict ─compliance lint→ render + QA gate → MP4

The API key is NEVER hard-coded here. It is read at runtime from (in order):
  1) env var ANTHROPIC_API_KEY  (if your shell has it), else
  2) a key file OUTSIDE any repo:  %USERPROFILE%\.anthropic_key   (you create it; this script only reads it)
Delete the key file + revoke the key when done.
"""
from __future__ import annotations
import os, sys, json
from pathlib import Path

for _s in (sys.stdout, sys.stderr):           # Windows console is cp1252; force UTF-8 for VN text
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pixelle_video.paths import out_dir as _out_dir
from pathlib import Path as _P
OUT     = str(_P(_out_dir()) / "NativeReel_aloe_brain.mp4")
DUMP    = ROOT / "aloe_brain_authored.json"
KEYFILE = Path.home() / ".anthropic_key"

# ── ProductBrief (de-timed; durations come from the real VO frame counts below) ──
BRIEF = {
    "brand": "EVELINE",
    "product": "Nước tẩy trang Eveline Aloe + Collagen 500ml",
    "palette": "lô hội xanh ngọc / emerald SÂU (deep, không chói); tone-shift vàng gold ở phần trust",
    "insight": "Da nhạy cảm tẩy trang xong vẫn khô căng, châm chích, cay mắt; sợ loại 'lau mãi không sạch' phải chà mạnh.",
    "arc": ["hook lô hội + collagen", "pain sau khi tẩy trang", "demo sạch makeup lì 1 lần lau",
            "3 tác động 1 bước", "trust xuất xứ EU", "cta combo"],
    "usp": ["Sạch makeup lì chỉ 1 lần lau, không chà xát mạnh",
            "Lô hội + collagen cấp ẩm, da không khô căng",
            "Dịu nhẹ, không cồn, pH cân bằng"],
    "pod": ["96% thành phần thiên nhiên", "Vegan", "Không cồn"],
    "pains": ["Khô căng, châm chích sau khi tẩy trang", "Cay xè mắt", "Lau mãi không sạch, phải chà nhiều lần"],
    "ingredients": ["Lô hội (Aloe Vera)", "Collagen", "Nước micellar dịu nhẹ"],
    "trust": ["Xuất xứ EU – Ba Lan", "Kiểm nghiệm da liễu", "Tem chống giả · CBMP"],
    "cta": {"size": "500ml dùng bền 2-3 tháng", "urgency": "Ưu đãi combo có hạn",
            "button": "Bấm giỏ hàng", "pills": ["Chính hãng EU", "Freeship", "Combo tiết kiệm"]},
    "assets": {
        "bottle": "aloe_bottle.png",
        "bgm": "bgm.mp3",
        "footage": {"hero": "alo_leaf.mp4", "pain": "aloe_pain.mp4", "demo": "aloe_demo.mp4", "cta": "aloe_skin.mp4"},
        "vo": [
            {"id": "hero",  "src": "avo1_hero_p.mp3",  "dur": 246},
            {"id": "pain",  "src": "avo2_pain_p.mp3",  "dur": 203},
            {"id": "demo",  "src": "avo3_demo_p.mp3",  "dur": 184},
            {"id": "three", "src": "avo4_three_p.mp3", "dur": 241},
            {"id": "trust", "src": "avo5_trust_p.mp3", "dur": 175},
            {"id": "cta",   "src": "avo6_cta_p.mp3",   "dur": 166},
        ],
    },
}


def resolve_key() -> str | None:
    """Key from (in order): env ANTHROPIC_API_KEY → CLI arg path → env ANTHROPIC_KEY_FILE → default keyfile.
    Reads with utf-8-sig (drops a Notepad BOM) and strips stray quotes. NEVER prints the value."""
    k = os.environ.get("ANTHROPIC_API_KEY")
    if k and k.strip():
        return k.strip()
    cands = []
    if len(sys.argv) > 1:
        cands.append(Path(sys.argv[1]))
    if os.environ.get("ANTHROPIC_KEY_FILE"):
        cands.append(Path(os.environ["ANTHROPIC_KEY_FILE"]))
    cands.append(KEYFILE)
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
    reuse = "--from-json" in sys.argv          # re-render Claude's saved data WITHOUT a new (billed) API call
    from pixelle_video.pipelines.brief_to_native import normalize_native_data, _lint_captions
    from pixelle_video.pipelines.native_koc import render_native_checked

    if reuse:
        if not DUMP.exists():
            print(f"✗ --from-json nhưng không thấy {DUMP.name}; chạy không cờ để Claude author trước.")
            return 2
        data = normalize_native_data(json.loads(DUMP.read_text(encoding="utf-8")))
        print(f"[1/4] DÙNG LẠI kịch bản đã lưu ({DUMP.name}) + re-normalize — KHÔNG gọi Claude (0 tốn API)")
    else:
        key = resolve_key()
        if not key:
            print("✗ Chưa có API key. Tạo file key NGOÀI repo (anh tự dán key vào — tôi không đụng giá trị):")
            print('   PowerShell:  "sk-ant-...KEY-CỦA-ANH..." | Out-File -NoNewline "$env:USERPROFILE\\.anthropic_key" -Encoding ascii')
            print("   rồi báo tôi chạy lại lệnh này.")
            return 2
        from pixelle_video.pipelines.brief_to_native import author_native_data, make_claude_complete
        print("[1/4] Claude (Opus 4.8) đang AUTHOR data dict từ ProductBrief …")
        llm = make_claude_complete(api_key=key)
        data = author_native_data(BRIEF, llm)

    DUMP.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"      → {len(data.get('beats', []))} beats; lưu {DUMP.name}")

    print("[2/4] Compliance lint (luật QC VN, fail-CLOSED) …")
    rep = _lint_captions(data)
    print(f"      ok={rep['ok']}  errors={len(rep.get('errors', []))}")
    for e in rep.get("errors", []):
        print("        ✗", e)
    if not rep["ok"]:
        print("      → BỊ CHẶN: data vi phạm compliance → KHÔNG render. (đây chính là cổng pháp lý hoạt động đúng)")
        return 1

    print("[3/4] Render NativeReel + QA gate (layout pre / audio+filmstrip post) — vài phút …")
    res = render_native_checked(data, out_path=OUT)

    print("[4/4] KẾT QUẢ:")
    print("      MP4      :", res.get("video_segment_path"))
    print("      duration :", res.get("duration"), "s")
    rr = res.get("render_rules", {})
    print("      layout   : ok=%s  warnings=%d" % (rr.get("ok"), len(rr.get("warnings", []))))
    for w in rr.get("warnings", []):
        print("        -", w)
    au = res.get("audio", {})
    print("      audio    : sr=%s mean=%sdB peak=%sdB clip=%s silent=%s audio_ok=%s" % (
        au.get("sample_rate"), au.get("mean_dbfs"), au.get("peak_dbfs"),
        au.get("clipping"), au.get("silent_ratio"), au.get("audio_ok")))
    print("      filmstrip:", res.get("filmstrip"))
    print("      QA_OK    :", res.get("qa_ok"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
