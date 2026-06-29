"""
native_koc — drive the NATIVE-KOC video style (OpenMontage `NativeReel` composition) through the
Pixelle×OpenMontage render bridge.

Why this exists: the high-converting native-KOC style (HOOK→PAIN→DEMO→…→TRUST→CTA, real footage +
product cutout + flowing 48kHz VO) used to be hand-coded as a new `.tsx` per product. `NativeReel`
made it DATA-DRIVEN: one composition, a product = a data dict. This module is the Python side —
build/hold that dict and render it via the SAME generic bridge that renders CommercialFilm.

Flow:  product data dict  ──RemotionRenderService(composition="NativeReel", shot_plan=data)──▶  MP4

The data dict mirrors NativeReel's props (theme + bottle + bgm + beats[]). Assets referenced by bare
filename must live in remotion-composer/public/ (pass an asset_manifest to stage them, or place
them there). Compliance is enforced upstream (services/compliance.py) on the script before authoring.

PHASE 2 (deferred): a ProductBrief→LLM(commercial-video.md skill)→data-dict "brain" that authors this
dict automatically from listing images + analysis. For now the dict is authored (see ALOE sample).
"""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, Optional

# ── sample: Eveline Aloe+Collagen micellar (mirrors src/data/aloeData.ts) ──
_GREEN = "#34B377"
ALOE: dict[str, Any] = {
    "brand": "EVELINE",
    "bottle": "aloe_bottle.png",
    "bgm": "bgm.mp3",
    "theme": {
        "bg": "radial-gradient(125% 100% at 50% 30%, #2E8A5E 0%, #1A6A47 40%, #0E4A32 74%, #083322 100%)",
        "goldBg": "radial-gradient(125% 100% at 50% 30%, #E7C778 0%, #C99C40 42%, #997322 76%, #6A4F18 100%)",
        "ink": "#06281A", "cardInk": "#0C4A31", "accent": _GREEN, "mint": "#7ED7A5",
        "hot": "#FFE39A", "gold": "linear-gradient(135deg,#F0D58A,#C99A38)", "orange": "#F2683C",
        "fillBlend": "rgba(20,90,60,0.16)", "baseColor": "#083322",
    },
    "beats": [
        {"type": "footageCaption", "dur": 264, "src": "alo_leaf.mp4", "blur": 10, "dark": 0.22,
         "headline": [{"t": "TẨY TRANG LÔ HỘI"}, {"t": "+ COLLAGEN", "hot": True}], "pos": 150, "size": 80,
         "bottle": True, "bottleH": 1000, "bottleYoff": 20, "badges": ["96% THIÊN NHIÊN", "VEGAN", "KHÔNG CỒN"],
         "vos": [{"src": "avo1_hero_p.mp3", "offset": 8}]},
        {"type": "painList", "dur": 220, "src": "aloe_pain.mp4",
         "headline": [{"t": "TẨY TRANG XONG"}, {"t": "VẪN…", "hot": True}],
         "pains": ["KHÔ CĂNG · CHÂM CHÍCH", "CAY XÈ MẮT", "LAU MÃI KHÔNG SẠCH"],
         "vos": [{"src": "avo2_pain_p.mp3", "offset": 6}]},
        {"type": "footageCaption", "dur": 200, "src": "aloe_demo.mp4",
         "headline": [{"t": "SẠCH MAKEUP LÌ"}, {"t": "CHỈ 1 LẦN LAU", "hot": True}], "pos": 150, "size": 70,
         "stickerText": "KHÔNG CHÀ XÁT MẠNH", "stickerTop": 1480, "vos": [{"src": "avo3_demo_p.mp3", "offset": 6}]},
        {"type": "valueCards", "dur": 258,
         "headline": [{"t": "3 TÁC ĐỘNG ·", "hot": True}, {"t": "1 BƯỚC"}],
         "cards": [
             {"n": "LÀM SẠCH SÂU", "s": "MAKEUP LÌ · CHỐNG NƯỚC · BỤI · DẦU", "c": _GREEN},
             {"n": "CẤP ẨM DƯỠNG", "s": "LÔ HỘI + COLLAGEN, DA KHÔNG KHÔ CĂNG", "c": "#3FB8A0"},
             {"n": "DỊU NHẸ", "s": "KHÔNG CỒN · pH CÂN BẰNG", "c": "#67B23E"}],
         "subSticker": "96% THÀNH PHẦN THIÊN NHIÊN · VEGAN", "bottleH": 500, "bottleYoff": -470,
         "vos": [{"src": "avo4_three_p.mp3", "offset": 6}]},
        {"type": "trust", "dur": 192, "stickerText": "CHÍNH HÃNG NHẬP KHẨU CHÂU ÂU",
         "cardTitle": "SẢN XUẤT TẠI EU · BA LAN", "cardSub": "KIỂM NGHIỆM DA LIỄU · TEM CHỐNG GIẢ · CBMP",
         "bottleH": 650, "bottleYoff": -280, "vos": [{"src": "avo5_trust_p.mp3", "offset": 6}]},
        {"type": "cta", "dur": 188, "topSticker": "500ML · DÙNG BỀN 2-3 THÁNG", "urgency": "ƯU ĐÃI COMBO CÓ HẠN",
         "button": "BẤM GIỎ HÀNG", "pills": ["CHÍNH HÃNG EU", "FREESHIP", "COMBO TIẾT KIỆM"], "bgSrc": "aloe_skin.mp4",
         "bottleH": 600, "bottleYoff": -300, "vos": [{"src": "avo6_cta_p.mp3", "offset": 8}]},
    ],
}


def render_native_sync(data: dict, *, out_path: str, service: Any = None,
                       asset_manifest: Optional[dict] = None, still_frame: Optional[int] = None) -> dict:
    """Render a native-KOC data dict to MP4 (or a still) via the generic Remotion bridge."""
    if service is None:
        from pixelle_video.services.remotion_render import RemotionRenderService
        service = RemotionRenderService()
    return service.render_sync(
        data, out_path=out_path, asset_manifest=asset_manifest,
        composition="NativeReel", still_frame=still_frame,
    )


async def render_native(data: dict, *, out_path: str, service: Any = None, **kw) -> dict:
    return await asyncio.to_thread(render_native_sync, data, out_path=out_path, service=service, **kw)


def render_native_checked(data: dict, *, out_path: str, service: Any = None,
                          asset_manifest: Optional[dict] = None, public_dir: Optional[str] = None, **kw) -> dict:
    """Render WITH the QA gate (from the 3-repo integration): static render_rules BEFORE (warn, fail-open),
    verify_audio + beat_filmstrip AFTER. Returns the render result enriched with qa verdicts so a caller
    (or the batch queue) can auto-flag a re-author instead of shipping a broken video."""
    from pixelle_video.services.qa import check_render_rules, verify_audio, beat_filmstrip
    pre = check_render_rules(data, public_dir=public_dir) if public_dir else check_render_rules(data)
    res = render_native_sync(data, out_path=out_path, service=service, asset_manifest=asset_manifest, **kw)
    out = res["video_segment_path"]
    res["render_rules"] = pre
    res["audio"] = verify_audio(out)
    res["filmstrip"] = beat_filmstrip(out, data.get("beats", []), str(Path(out).with_suffix("")) + "_qa.png")
    res["qa_ok"] = bool(pre["ok"] and res["audio"].get("audio_ok"))
    return res


# ── smoke: prove the bridge renders NativeReel from an EXTERNAL data dict (not the .tsx default) ──
if __name__ == "__main__":
    import tempfile
    out = Path(tempfile.gettempdir()) / "nativereel_smoke.png"
    res = render_native_sync(ALOE, out_path=str(out), still_frame=120)
    print("RENDERED:", res["video_segment_path"], "| exists:", Path(res["video_segment_path"]).exists())
    print("ARGV    :", " ".join(res["argv"]))
