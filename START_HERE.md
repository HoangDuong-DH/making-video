# START HERE — KOC-Video-Studio (đọc file này đầu tiên)

> Bạn (hoặc một phiên Claude Code mới) mở dự án này → đọc hết file này là nắm được
> **cái gì / ở đâu / chạy sao / làm video sản phẩm mới thế nào**. Không phụ thuộc memory.

> ⚠️ **CHUẨN BẮT BUỘC** (chi tiết trong `CLAUDE.md`): **NO-HARDCODE** (2-layer) · **TASTE anti-slop guardrail** (`docs/superpowers/specs/taste-guardrail.md`) · **SUPERPOWERS** (TDD + verify bằng bằng chứng, cổng = `verify.ps1`) · **COMPLIANCE semantic**. Đừng tạo AI-slop; **tiết chế > nhồi**.

## Đây là gì
Hệ thống làm **video quảng cáo Shopee VN** (mỹ phẩm Nga/EU — Eveline Aloe, v.v.) theo
phong cách **native-KOC dọc 1080×1920**. Hai hệ con nói chuyện qua **JSON + subprocess render**
(không import chéo):
- **`pixelle/`** — app Python: "bộ não" Claude tạo data dict → cổng compliance → render bridge → QA → **Editor Agent** (deterministic + 1 vision taste pass) → finishing (tăng tốc).
- **`openmontage/`** — engine **Remotion `NativeReel.tsx`** (1 composition data-driven) + assets (`remotion-composer/public`) + **VieNeu-TTS** (`vieneu/`, lồng tiếng Việt) + script cắt ảnh (`bottle_cut.py`, `cut_*.py`) + **`skills/`** (152 file: core/creative/meta/pipelines — canonical `creative/commercial-video.md`).
- **`external_repos/`** — 5 repo skill/tham chiếu người dùng cung cấp, gom kèm để đủ bộ: **taste-skill** + **superpowers** (rubric + kỷ luật đã bake vào `editor_critic.py` + verify-before-done), **video-use** (mẫu editor-loop hard/taste), **NarratoAI** (mẫu data→SRT + JSON-repair), **moviepy** (mẫu ffmpeg-recipe → `finishing.py`). Đây là NGUỒN GỐC các kỹ thuật đã áp; muốn mở rộng thì đọc lại ở đây.

## Cài 1 lần
```powershell
cd D:\KOC-Video-Studio
powershell -ExecutionPolicy Bypass -File .\setup.ps1   # dựng 3 venv + npm install
setx ANTHROPIC_API_KEY "sk-ant-..."                    # key Claude (mở lại shell sau đó)
```
Yêu cầu PATH: **uv**, **node/npm v24**, **ffmpeg v8**.

## Pipeline (thứ tự chuẩn)
```
ProductBrief → brief_to_native (Claude Opus 4.8 tạo data dict)
            → compliance.py (cổng fail-CLOSED: cấm trị/100%/vĩnh viễn…)
            → render (NativeReel.tsx qua remotion_render bridge)
            → qa.py (findings + verify_audio 48k + beat_frames_hires full-res)
            → agents/editor.finalize (auto_patch 0-token → 1 vision critic REPORT → sửa tay theo lỗi)
            → finishing.speed_up (+20%)
```
File then chốt:
- **Data video Aloe:** `pixelle/aloe_brain_authored.json` (sửa CÁI NÀY, không sửa defaultProps).
- **Engine:** `openmontage/remotion-composer/src/NativeReel.tsx` (beat types: footageCaption/painList/ingredientMacros/valueCards/trust/cta…).
- **Chạy nhanh:** `cd pixelle ; .\.venv\Scripts\python run_editor.py --from-json`
- **Path portable:** `pixelle/pixelle_video/paths.py` (env: `KOC_REMOTION_DIR/KOC_PUBLIC_DIR/KOC_OUT_DIR`).

## Làm VIDEO SẢN PHẨM MỚI (quy trình lặp lại)
1. **Chuẩn bị asset → `openmontage/remotion-composer/public/`:**
   - Cắt chai/logo: sửa src/dst trong `openmontage/bottle_cut.py` (hoặc `cut_logo.py`) → `.\.venv\Scripts\python bottle_cut.py` (rembg isnet + alpha matting).
   - Footage: tải clip Á/thật hợp tông listing → bỏ vào `public/` (đặt tên `<prod>_*.mp4`).
   - Lồng tiếng: sửa lời trong `openmontage/vieneu/gen_alovo2.py` → chạy bằng venv vieneu (48kHz, giọng "Trúc Ly").
2. **Tạo data dict:** copy `aloe_brain_authored.json` → `<prod>_brain.json`, đổi theme + beats + asset + VO; HOẶC để Claude tự author qua `brief_to_native`.
3. **Render + editor:** `run_editor.py` (trỏ tới json mới) → xem still/QA → sửa theo lỗi critic (critic khắt khe, dùng *danh sách lỗi* không phải điểm) → `finishing.speed_up`.
4. **Bạn chấm** là chuẩn cuối. Mỗi listing giữ tông màu/insight riêng, KHÔNG clone template.

## Luật COMPLIANCE (quảng cáo VN) — nhớ khi viết chữ on-screen
KHÔNG: trị/đặc trị · 100% (như hiệu quả) · vĩnh viễn · tái tạo · tuyệt đối · hiệu quả tuyệt đối.
"Nga/EU/Ba Lan" = **XUẤT XỨ** (không phải công dụng). Không giá cứng → dùng "ưu đãi". `compliance.py` chặn tự động.

## Prompt mồi cho session Claude mới (copy-paste)
> Dự án ở `D:\KOC-Video-Studio` (đã setup, key trong env `ANTHROPIC_API_KEY`). Đọc `START_HERE.md`
> và skill `openmontage/skills/creative/commercial-video.md`. Tôi muốn làm video KOC dọc cho
> **[TÊN SẢN PHẨM + link listing]** theo đúng pipeline hiện có (brain→compliance→render→QA→editor→finishing),
> chất lượng như bản Aloe `NativeReel_aloe_v16`. Bắt đầu bằng việc chuẩn bị asset + đề xuất data dict.
