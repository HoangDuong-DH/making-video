"""
editor_critic — the ONE optional vision pass (TASTE only, fail-OPEN).

Deterministic code (qa.check_render_rules + verify_audio + auto_patch) already owns production-CORRECTNESS
(layout/timing/asset/loudness). Spending vision tokens to re-detect '>3 badges' or 'VO overruns' is waste — so
this pass judges ONLY what code cannot measure: composition, product prominence, visual hierarchy, whether the
copy reads strong, whether a beat feels too long/short. It returns whitelisted edit ops (editor_edits), capped
at ONE call. Per the design critic: deterministic-first, 1 LLM pass, never an unbounded "edit until good" loop.

NOTE (honest): beat_filmstrip samples 1 frame MID-beat, so this pass can judge static composition but NOT
cut transitions/flashes (that needs cut-boundary sampling — comes with the Track-1 engine work).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

CHECKLIST = """Bạn là GIÁM ĐỐC NGHỆ THUẬT KHÓ TÍNH chấm 1 quảng cáo Shopee VN dọc (1080x1920). Bạn nhận NHIỀU ẢNH FULL-RES, MỖI ảnh = 1 beat (1 frame giữa beat), theo ĐÚNG thứ tự beat 0,1,2,... — nhìn KỸ chi tiết (viền màu, icon, vật liệu glass/shadow, glow) vì ảnh đã đủ nét. Chấm thật, KHÔNG nể nang — phần lớn video tự-động ở mức 3-5/10.
BAND ĐIỂM (mặc định khởi đầu = 5, KHÔNG tự nâng nếu không có lý do):
  9-10 = đẳng cấp brand global, không tì vết.   7-8 = tốt, chỉ vài lỗi nhỏ.   5-6 = tạm nhưng nhiều chỗ "rẻ tiền".
  3-4 = nghiệp dư/máy móc, lỗi craft RÕ.          1-2 = hỏng.
QUÉT "TẠI SAO TRÔNG RẺ TIỀN" — mỗi dấu hiệu THẤY ĐƯỢC phải GHI vào issues kèm điểm trừ (delta):
  - Sản phẩm KHÔNG phải tâm điểm rõ ràng / bị crop / bị che / TRÔI NỔI giữa nền trống, không bóng đổ để "đặt" xuống   (delta -2)
  - Cutout chai có viền/halo/quầng trắng, rìa răng cưa, hoặc còn dư nền (crop không sát)                              (delta -2)
  - Tiêu đề chỉ dựa vào CỠ TO + viền dày, không có phân cấp thật; chữ mỗi cảnh một cỡ                                  (delta -1)
  - "Pill-soup": cùng 1 viên bo tròn trắng phẳng + 1 icon, lặp lại nhiều lần, không phân vai/không vật liệu           (delta -1)
  - Nền 1 màu phẳng lặp lại ở nhiều cảnh (đơn điệu)                                                                     (delta -1)
  - Khoảng trống CHẾT mênh mông, nội dung dồn 1 góc, bố cục mất cân                                                     (delta -1)
  - Phần tử "hero" (số lớn / icon nền) mờ nhạt như bóng ma thay vì PHÁT SÁNG nổi bật                                   (delta -1)
  - Badge/chip/animation đều MỘT kiểu, không vật liệu (glass/gradient/shadow), nhìn chán                               (delta -1)
  - Bạn cộng (delta +1) chỉ khi thấy chi tiết craft thật xuất sắc (vật liệu, ánh sáng, phân cấp tinh tế).
LƯU Ý KỸ THUẬT: frame lấy GIỮA beat → KHÔNG đánh giá được chuyển cảnh/giật/flash. Nếu nghi, GHI "không kiểm được từ frame giữa beat", ĐỪNG cho điểm phần chuyển cảnh.
LUẬT CHẤM (BẮT BUỘC, audit-first): liệt kê MỌI dấu hiệu kèm delta vào issues TRƯỚC; rồi score = 5 + tổng(delta đã ghi), kẹp [1,10]. TUYỆT ĐỐI không được nói 8 trong khi đang liệt kê 4 lỗi — điểm phải khớp tổng delta.
COMPLIANCE: tuyệt đối KHÔNG đề xuất chữ có trị/đặc trị/100%/hiệu quả tuyệt đối/vĩnh viễn/tái tạo; "EU/Nga/Ba Lan" = xuất xứ."""

EDIT_VOCAB = """Trả về DUY NHẤT 1 JSON (không markdown):
{"pass": bool, "score": 1-10, "issues": [{"beat": int, "delta": -2|-1|0|1, "note": "dấu hiệu rẻ tiền cụ thể"}], "edits": [<op>]}
score PHẢI = 5 + tổng(các delta trong issues), kẹp [1,10]. pass=true CHỈ khi score>=8.
op CHỈ được thuộc các loại sau (sai sẽ bị bỏ):
  {"op":"set_size","beat":i,"size":52|62|72|80}
  {"op":"bump_yoff","beat":i,"delta":int}            # +xuống / -lên, |delta|<=400
  {"op":"set_bottleH","beat":i,"bottleH":420..1100}
  {"op":"trim_badges","beat":i,"keep":int}
  {"op":"edit_copy","beat":i,"field":"stickerText|topSticker|urgency|button|subLine|subSticker|cardTitle|cardSub","text":"CHỮ HOA"}
  {"op":"reorder","order":[hoán vị các chỉ số beat]}
Đừng bịa beat/asset. Nếu đã 9-10/10 thì pass=true, edits=[]. Ưu tiên ÍT sửa, mỗi sửa phải có lý do trong issues."""


def make_claude_vision(*, model: str = "claude-opus-4-8", api_key=None, max_tokens: int = 6000, effort: str = "high"):
    """Image-capable sibling of brief_to_native.make_claude_complete. Reads ANTHROPIC_API_KEY from env by default;
    NEVER hard-code the key. Returns critique(png_path, prompt)->str (the model's JSON text)."""
    import anthropic
    import base64
    client = anthropic.Anthropic(api_key=api_key)

    def critique(images, prompt: str) -> str:
        """images: a single path OR a list of paths (one hi-res frame per beat, in beat order)."""
        paths = [images] if isinstance(images, str) else list(images)
        content: list = []
        for p in paths:
            b64 = base64.standard_b64encode(open(p, "rb").read()).decode("ascii")
            mt = "image/png" if str(p).lower().endswith(".png") else "image/jpeg"
            content.append({"type": "image", "source": {"type": "base64", "media_type": mt, "data": b64}})
        content.append({"type": "text", "text": prompt})
        msg = client.messages.create(
            model=model, max_tokens=max_tokens,
            thinking={"type": "adaptive"}, output_config={"effort": effort},
            messages=[{"role": "user", "content": content}],
        )
        return "".join(b.text for b in msg.content if b.type == "text")
    return critique


def _repair_json(text: str):
    """NarratoAI's JSON-repair ladder so a slightly-malformed critique never aborts the pass."""
    if not text:
        return None
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\n?|\n?```$", "", t).strip()
    s, e = t.find("{"), t.rfind("}")
    if s != -1 and e != -1:
        t = t[s:e + 1]
    for attempt in (t, re.sub(r",\s*([}\]])", r"\1", t)):     # drop trailing commas
        try:
            return json.loads(attempt)
        except Exception:
            continue
    return None


def build_prompt(beats_summary: list, render_rules: dict, audio: dict) -> str:
    soft = [w for w in render_rules.get("warnings", []) if "[layout]" in w and ("tiny" in w or "overflow" in w)]
    return (
        f"{CHECKLIST}\n\nDANH SÁCH BEAT (chỉ số · loại · thời lượng · CHỈ được sửa qua các op này):\n"
        + "\n".join(f"  {b['i']}. {b['type']} · {b['dur']}f · sửa được: {', '.join(b.get('ops', []))}" for b in beats_summary)
        + (f"\n\nGhi chú mềm còn lại từ máy (tham khảo, đừng lặp lại): {soft}" if soft else "")
        + f"\nÂm thanh: mean={audio.get('mean_dbfs')}dB peak={audio.get('peak_dbfs')}dB ok={audio.get('audio_ok')}\n\n"
        + EDIT_VOCAB
    )


def vision_patch_once(data: dict, video_path: str, render_rules: dict, audio: dict, llm_vision):
    """Run ONE vision critique on HI-RES per-beat frames → whitelisted edits (validated + compliance-relinted).
    video_path = the rendered MP4; one full-res frame is sampled mid-each-beat (beat_frames_hires) so the critic
    actually SEES borders/icons/material the small contact-sheet downscaled away. Returns (data2, report)."""
    from pixelle_video.agents.editor_edits import editable_ops
    from pixelle_video.services.qa import beat_frames_hires
    beats = data.get("beats", [])
    summary = [{"i": i, "type": b.get("type", "?"), "dur": b.get("dur", 0), "ops": editable_ops(b)} for i, b in enumerate(beats)]
    frames = beat_frames_hires(video_path, beats, str(Path(video_path).with_suffix("")) + "_critic")
    if not frames:
        return data, {"applied": [], "rejected": [], "error": "no frames extracted from video"}
    raw = llm_vision(frames, build_prompt(summary, render_rules, audio))
    crit = _repair_json(raw)
    if not crit:
        return data, {"applied": [], "rejected": [], "error": "no parseable JSON", "raw": (raw or "")[:600]}
    from pixelle_video.agents.editor_edits import apply_edits
    data2, applied, rejected = apply_edits(data, crit.get("edits", []))
    return data2, {
        "score": crit.get("score"), "pass": crit.get("pass"), "issues": crit.get("issues", []),
        "applied": applied, "rejected": [f"{o} :: {r}" for o, r in rejected],
    }
