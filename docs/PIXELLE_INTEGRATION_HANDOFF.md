# OpenMontage × Pixelle-Video — Integration Handoff (chi tiết)

> Mục tiêu: hợp nhất thành **1 platform "from brief to published video"** — **Pixelle** = lớp UI/API/workflow/phân phối · **OpenMontage** = engine sản xuất + governance + skill. Kết hợp SÂU, LOGIC, **hạn chế conflict**, không trùng lặp, không vứt bỏ nội dung.

Nguyên tắc vàng: **một SOURCE OF TRUTH cho mỗi mối lo** (không 2 nơi cùng làm 1 việc). Bridge bằng **contract dữ liệu**, không copy code.

---

## 1. Bản đồ SỞ HỮU (ai làm gì trong platform hợp nhất)

| Mối lo | Chủ trong merged | Bên còn lại đóng vai | Lý do |
|---|---|---|---|
| **UI người dùng** | Pixelle (Streamlit :8501) | — | OpenMontage không có UI |
| **API / batch / async** | Pixelle (FastAPI :8000) | OpenMontage được gọi như render-backend | Pixelle có sẵn task manager + routers |
| **Bộ não kịch bản (brand/script/compliance)** | **OpenMontage skill `commercial-video` v3.2** (nạp làm system-prompt) | Pixelle `LLMService` thực thi call | Skill = tri thức; Pixelle = runtime |
| **Sinh asset AI (image/video/TTS)** | Pixelle ComfyUI/RunningHub workflows | OpenMontage cấp prompt-guide (video-gen-prompting, seedance...) | Pixelle đã có engine workflow |
| **Composition / RENDER cao cấp** | **OpenMontage Remotion** (BrandFilm3/4) | Pixelle gọi qua subprocess + giữ HTML-template cho mode nhanh | Remotion = product-showcase đỉnh; HTML không có callout/giá/badge |
| **Giọng đọc (TTS) VN** | Pixelle Edge-TTS / Index-TTS (chính) | VieNeu = workflow fallback free | Edge/Index chất lượng > VieNeu |
| **Xử lý media (cut/mux/grade)** | FFmpeg (chung) — Pixelle `services/video.py` + OpenMontage recipe | — | Cả 2 đã dùng |
| **Cutout / composite-mist** | OpenMontage asset-recipe (rembg + Pexels screen-blend) → thành Pixelle service | Pixelle gọi | Craft mới của session này |
| **Governance (cost/checkpoint/compliance)** | OpenMontage (`cost_tracker`, checkpoint-protocol, TẦNG 7 compliance) → port làm Pixelle middleware | Pixelle hook vào pipeline | Pixelle hiện thiếu |
| **Lưu trữ/history/phân phối** | Pixelle (`persistence`, `history_manager`, `/files`) | — | Pixelle có sẵn |
| **Tool registry / selector** | OpenMontage (chọn model theo nhu cầu) HOẶC Pixelle config | 1 trong 2 (xem Conflict #1) | Tránh 2 registry |

---

## 2. HANDOFF CONTRACTS (interface dữ liệu — chống conflict cốt lõi)

Hai hệ nói chuyện qua **4 artifact JSON chuẩn hoá** (không gọi code chéo). Đây là "ngôn ngữ chung":

### 2.1 `ProductBrief` — Pixelle UI thu thập → OpenMontage skill tiêu thụ
```jsonc
{
  "product": { "name": "Xịt Tinh Dầu Sả Chanh", "brand": "tdsc",
    "sizes": ["100ml","250ml","500ml"], "ingredient": "tinh dầu sả chanh (lemongrass)",
    "category": "household essential-oil spray" },
  "listing": { "price": null, "rating": 5.0, "sold": null,
    "reviews": ["...nguyên văn..."], "claims_shop": ["..."] },
  "assets": { "product_images": ["sa chanh.png"], "ref_video": null },
  "platform": "shopee_vn|tiktok", "aspect": "9:16", "style": "narrative|flash",
  "compliance_region": "VN"
}
```
> Map đúng **TẦNG 1 (data sheet)** của skill commercial-video. Pixelle thêm 1 form "Commercial VN" thu các trường này.

### 2.2 `ShotPlan` / `SHOTS[]` — **CONTRACT QUAN TRỌNG NHẤT** (LLM+skill sinh → Remotion render)
Đây chính là cấu trúc `SHOTS[]` tôi đã dựng trong `BrandFilm3/4`. Chuẩn hoá thành schema:
```jsonc
{
  "theme": { "green":"#456809","sage":"#c3d7b5","gold":"#FFCf6b","accent":"#E8932E" },
  "audio": { "narration_lines": [{ "text":"...", "voice":"vieneu|edge" }],
             "bgm":"bgm.mp3", "sfx_on_cuts": true, "tempo_atempo": 1.13 },
  "shots": [
    { "kind":"human|sprayhero|branded|texture|chips|cta|offer",
      "src":"asset_id", "cap":"...", "emph":["..."], "big":"...", "sub":"...",
      "bullets":["..."], "badge":{ "text":"...","color":"#..","pos":"tr" },
      "dur_frames": 95, "trans":"slideR|fade", "td": 10, "narration_idx": 0 } 
  ],
  "grade": true, "duration_target_s": 32, "fps": 30, "size":[1080,1920]
}
```
> **Đây là cầu nối số 1.** OpenMontage skill (não) xuất JSON này; Remotion renderer (đã param hoá) tiêu thụ. Pixelle chỉ chuyển tiếp.

### 2.3 `AssetManifest` — gen/asset xong → Remotion dùng
```jsonc
{ "cutouts": {"product":"cut_sachanh.png"}, "stock":{"lemongrass":"lemongrass_macro.mp4"},
  "fx":{"mist":"fx/mist.mp4"}, "ai_clips":{}, "tts":{"vo_n1":"vo_n1_p.mp3"} }
```
> Sinh bởi: rembg (cutout) · Pexels (stock) · ComfyUI/RunningHub (ai_clips) · TTS service. OpenMontage composite-mist recipe biến thành 1 bước trong đây.

### 2.4 `RenderRequest` — Pixelle → OpenMontage Remotion service
```jsonc
{ "composition":"BrandFilm3|BrandFilm4", "props": <ShotPlan + AssetManifest>,
  "out":"output/{task_id}/final.mp4", "concurrency":1 }
```
> Pixelle service `remotion_render.py` shell: `npx remotion render src/index.tsx <comp> <out> --props=<json> --concurrency=1`. **Cần param hoá BrandFilm bằng Zod** (việc làm ngay).

---

## 3. CONFLICT MATRIX (chỗ chồng chéo + cách hợp nhất)

| # | Mối lo | Pixelle có | OpenMontage có | Xung đột | XỬ LÝ (winner / bridge) |
|---|---|---|---|---|---|
| 1 | **Chọn model AI** | config.yaml workflow tĩnh | `video_selector`/registry (chọn theo nhu cầu) | 2 cơ chế chọn | **Pixelle config là chủ** (đơn giản); OpenMontage skill chỉ *gợi ý* "cần model giữ-nhãn/native-audio" → map sang workflow Pixelle |
| 2 | **RunningHub/ComfyUI client** | ComfyKit + runninghub_api_key | OpenAPI v2 recipe (session) | 2 client | **1 client = ComfyKit của Pixelle**; recipe OpenMontage chỉ là tri thức (node-id, coin-vs-USD) |
| 3 | **FFmpeg** | services/video.py | recipe rời rạc | trùng lệnh | **Gom vào services/video.py**; recipe craft (VO chain, ducking, composite) thành hàm trong đó |
| 4 | **TTS** | Edge/Index-TTS | VieNeu (session) | 2 nguồn giọng | **Edge/Index chính** (chất lượng); VieNeu thành 1 workflow `tts_vieneu.json` (free fallback) |
| 5 | **Composition** | HTML template + moviepy | Remotion BrandFilm | 2 renderer | **KHÔNG bỏ cái nào**: HTML = mode "nhanh/standard"; **Remotion = mode "commercial cao cấp"** (badge/giá/offer/grade). `video.py` route theo `style` |
| 6 | **Kịch bản LLM** | content_generators generic | commercial-video skill TẦNG 0-9 | prompt khác nhau | **Skill = system-prompt** cho pipeline commercial; pipeline standard giữ generic |
| 7 | **Pipeline** | 5 (standard/asset/dh/i2v/motion) | 13 (hybrid/cinematic/...) | 2 bộ | **Giữ 5 của Pixelle + thêm 1**: "commercial-vn" (map sang tri thức hybrid/cinematic của OpenMontage) |
| 8 | **Governance** | (thiếu) | cost-tracker/checkpoint/compliance | không | **Port thêm** làm middleware Pixelle (không xung đột, chỉ bổ sung) |
| 9 | **Typography/grade/craft** | template CSS | TẦNG 9 (lineHeight≥1.18, GradeOverlay, anti-slideshow) | — | Craft chỉ tồn tại ở **Remotion renderer** (đã có trong BrandFilm) → tự nhiên không đụng HTML |

---

## 4. ⭐ SKILL HANDOFF TABLE — bản đồ ĐẦY ĐỦ skill OpenMontage → bề mặt Pixelle

> Yêu cầu của anh: skill OpenMontage phải đầy đủ + **adapt các skill dựng trong session này**. Cột "Bề mặt Pixelle" = nơi nội dung skill được nhúng.

### 4A. SKILL DỰNG/TIẾN HOÁ TRONG SESSION NÀY (ưu tiên adapt)

| Skill (session) | Nội dung cốt lõi | Bề mặt Pixelle nhập vào | Cách adapt | Conflict |
|---|---|---|---|---|
| **`commercial-video` v3.2 + TẦNG 9** | Engine VN: data→brand→script→tempo→audio→compliance + craft (premium-vs-phèn, typography VN, anti-slideshow, composite-mist, voice-sync, offer/CTA, cost AI) | LLM system-prompt của pipeline "commercial-vn" + spec cho Remotion renderer | Nạp full file làm planning brain → xuất `ShotPlan`; TẦNG 9 → tham số mặc định của BrandFilm | Conflict #6 |
| **`BrandFilm3` (narrative)** | Composition Remotion: hero composite-mist, badge scene, grade điện ảnh, KCap, voice-sync per-shot | **Remotion renderer** (composition đăng ký) | Param hoá bằng Zod (SHOTS+theme+assets+audio) → Pixelle render qua RenderRequest | Conflict #5 |
| **`BrandFilm4` (FLASH)** | Style Shopee/TikTok: cut-punch, offer premium, VO 3-beat, no stock-người | Remotion renderer (composition thứ 2) | Như trên; `style:"flash"` route tới đây | Conflict #5 |
| **`runninghub-api-recipe`** (memory) | OpenAPI v2 (upload→run→query), node-id, **coin-only vs USD**, app preset-nhân-vật trap | Tri thức cho Pixelle ComfyUI/RunningHub config + cost-guard | Ghi vào docs + cost middleware (cảnh báo USD) | Conflict #2 |
| **composite-mist + rembg + Pexels pipeline** | chai sắc nét + khói thật blend screen 2 lớp; rembg cutout; Pexels stock | Pixelle **service mới** `services/composite.py` | Đóng gói thành bước AssetManifest | Conflict #3 |
| **`video-production-system`** (memory) | hệ data-driven SHOTS tái dùng, hybrid-by-strength | Tài liệu kiến trúc cho pipeline commercial | Tham chiếu | — |

### 4B. SKILL CREATIVE (Layer 2) — bộ não sản xuất

| Skill | Nội dung | Bề mặt Pixelle | Adapt |
|---|---|---|---|
| `storytelling.md` | cấu trúc hook/narrative, Mayer | LLM prompt (script stage) | nhập vào content_generators cho commercial |
| `sound-design.md` | ducking, LUFS, SFX timing, TTS mix | services/video.py (audio) + ShotPlan.audio | thành hàm mix chuẩn |
| `typography.md` | font, safe-zone, caption | Remotion renderer (đã có ở BrandFilm) | mặc định composition |
| `video-gen-prompting.md` + `prompting/{seedance,veo,ltx,grok,sora,hunyuan}` | cấu trúc prompt từng model AI video | **prompt cho ComfyUI/RunningHub workflow** | content_generators sinh prompt theo model Pixelle chọn |
| `image-gen-usage.md`/`image-provider-usage.md` | prompt ảnh, hero reference, chọn provider | ComfyUI image workflow prompt | như trên |
| `broll-planning.md` + `stock-sourcing-usage.md` | stock-vs-gen decision, Pexels params | service composite/asset (Pexels) | hàm sourcing |
| `video-editing.md`/`video-stitching.md` | cut/pacing/rhythm, stitch | services/video.py | tham số edit |
| `cinematic.md`/`short-form.md`/`long-form.md`/`animation-pipeline.md` | guidance theo format | chọn composition + ShotPlan defaults | map style→composition |
| `music-gen-usage.md` | BPM, prompt nhạc | Pixelle BGM service | bổ sung |
| `bg-remove-usage.md` | rembg model, alpha | service composite (rembg) | đã dùng |
| `lip-sync-usage.md`/`talking-head-gen-usage.md` | wav2lip, digital human | **Pixelle digital_human pipeline** (đã có!) | nhập guidance |
| `data-visualization.md`/`diagram-gen-usage.md` | chart/diagram | Remotion charts (nếu cần infographic) | optional |
| `enhancement-strategy.md`/`upscale-usage.md`/`face-restore-usage.md` | overlay, upscale, face | Pixelle enhancement (optional) | optional |
| `scene-detect-usage.md`/`video-understand-usage.md` | scene/QA | Pixelle asset/video analysis (đã có) | nhập |

### 4C. SKILL CORE (Layer 2) — hạ tầng

| Skill | Bề mặt Pixelle | Adapt |
|---|---|---|
| `core/ffmpeg.md` | services/video.py | recipe chuẩn |
| `core/remotion.md` | Remotion renderer service | khi nào dùng Remotion vs HTML |
| `core/hyperframes.md` | (tuỳ chọn renderer thứ 3) | nếu muốn HTML/GSAP cao cấp |
| `core/color-grading.md` | GradeOverlay (Remotion) + ffmpeg | đã có ở BrandFilm |
| `core/whisperx.md`/`subtitle-sync.md` | Pixelle subtitle | caption sync |

### 4D. SKILL META — quy trình & governance

| Skill | Bề mặt Pixelle | Adapt |
|---|---|---|
| `meta/reviewer.md` | middleware QA sau render (TẦNG 8 nghiệm thu) | hook check |
| `meta/checkpoint-protocol.md` | điểm duyệt trong pipeline UI | nút "duyệt sample" |
| `meta/creative-intake.md`/`video-reference-analyst.md` | form intake + phân tích ref | UI input |
| `meta/skill-creator.md`/`capability-extension.md` | thêm skill/tool mới | dev guide |
| `meta/animation-runtime-selector.md` | chọn runtime | route composition |

### 4E. LAYER 3 (.agents/skills) — tri thức vendor (giữ nguyên, không port)
`remotion-best-practices, ffmpeg, flux-best-practices, bfl-api, seedance-2-0, ltx2, elevenlabs, music, sound-effects, ai-video-gen...` → **tham chiếu khi cần**, không nhúng (đó là kiến thức công nghệ thô, Pixelle/OpenMontage gọi khi dùng tool tương ứng).

---

## 5. LỘ TRÌNH (phân pha + file cụ thể)

| Pha | Việc | File/đụng đến | Tiêu chí xong |
|---|---|---|---|
| **1 — Cầu RENDER (leverage cao nhất)** | Param hoá `BrandFilm3/4` bằng Zod (SHOTS+theme+assets+audio thành props); viết `pixelle_video/services/remotion_render.py` shell `npx remotion render --props` | `remotion-composer/src/BrandFilm3.tsx`, `Root.tsx` (calculateMetadata theo prop), service mới Pixelle | Pixelle truyền 1 JSON → ra MP4 cao cấp |
| **2 — Cầu NÃO** | Pipeline `web/pipelines/commercial.py` + `pixelle_video/pipelines/commercial.py`; LLM dùng `commercial-video.md` làm system-prompt → xuất `ShotPlan` | pipeline mới + content_generators | Nhập ProductBrief → ra ShotPlan đúng compliance |
| **3 — Cầu ASSET** | `services/composite.py` (rembg+Pexels+mist); TTS VieNeu thành workflow; nối ComfyUI cho ai_clips | services mới + workflows/ | AssetManifest tự sinh |
| **4 — Governance** | Port cost-tracker + compliance-check (TẦNG 7) + reviewer (TẦNG 8) làm middleware | lib mới Pixelle | Cảnh báo USD + quét từ cấm + QA |
| **5 — Hợp nhất + batch** | 1 config RunningHub; async API nhân 8 mùi; history | config.yaml + api/routers | Batch 8 mùi 1 lệnh |
| **6 — MCP (tuỳ chọn)** | Expose gen Pixelle thành MCP (có `fastmcp`); agent OpenMontage điều phối | api MCP | End-to-end agent |

---

## 6. VIỆC LÀM NGAY (Pha 1 — đòn bẩy lớn nhất)
1. **Param hoá `BrandFilm3.tsx`**: chuyển `SHOTS`, `NARR`, theme, asset thành **props (Zod schema)** + `calculateMetadata` tính `durationInFrames` từ props (thay vì hardcode 977).
2. **`Root.tsx`**: thêm `schema` + `defaultProps` cho BrandFilm3/4 (giống pattern StoryboardA đã có sẵn trong Root).
3. **Service Pixelle** `remotion_render.py`: nhận `RenderRequest` → ghi props.json → `npx remotion render src/index.tsx BrandFilm3 out.mp4 --props=props.json --concurrency=1` → trả path.
4. Test: 1 `ShotPlan` JSON (chính bản Sả Chanh hiện tại) → render qua service → ra đúng FINAL13.

> Một cầu nối này biến **toàn bộ craft của session** (BrandFilm + TẦNG 9) thành **renderer dùng được trong UI Pixelle** — nền cho mọi pha sau.

---

## 7. Rủi ro & lưu ý chống conflict
- **Node trong Pixelle (Python):** Remotion cần `npx`/node — Pixelle đã dùng FFmpeg; thêm node là deps mới (đã có `remotion-composer/node_modules` ở OpenMontage → trỏ tới đó qua subprocess, KHÔNG nhúng vào Python env).
- **Không merge code 2 repo** — bridge qua **contract JSON + subprocess**. OpenMontage `remotion-composer` đứng riêng làm render-backend.
- **Một source of truth/skill** — skill chỉ ở `OpenMontage/skills/creative/commercial-video.md` (v3.2); Pixelle *nạp* nó, không copy. Tiến hoá = sửa 1 chỗ.
- **RunningHub**: 1 client (ComfyKit), 1 key trong config.yaml; recipe OpenMontage chỉ là tri thức.
