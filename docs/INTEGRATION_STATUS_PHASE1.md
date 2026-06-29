# Pixelle × OpenMontage — Integration STATUS (Phase 1 ✅ done & verified)

> Thực thi theo `PIXELLE_INTEGRATION_HANDOFF.md`. Bridge qua **contract JSON + subprocess**, KHÔNG merge code.
> Cập nhật quan trọng vs handoff: craft đã tiến hoá từ BrandFilm3/4 → **BrandFilm8/9** (có karaoke). Pha 1 vì vậy
> tạo composition generic mới **`CommercialFilm`** (tổng quát hoá BF9), KHÔNG đụng BF8/9 (giữ làm golden master).

## Pha 1 — RENDER BRIDGE (✅ hoàn tất, đã verify end-to-end)

Luồng: **ShotPlan JSON → `npx remotion render CommercialFilm --props=plan.json` → MP4 cao cấp**.

| File | Vai trò | Trạng thái |
|---|---|---|
| `OpenMontage/remotion-composer/src/CommercialFilm.tsx` | Composition generic Zod-param (theme + shots + audio + karaoke). Tổng quát hoá craft BF9: footage/product/compare/ingredients/combo/cta + transition thiết kế + karaoke word-pop + SFX-on-cuts + GradeOverlay + Flash | ✅ compile, render parity |
| `…/src/velvetFilmData.ts` | defaultProps = data Velvet (baseline regression) | ✅ |
| `…/src/Root.tsx` | Đăng ký `CommercialFilm` (schema + calculateMetadata + defaultProps). BF8/9 byte-identical | ✅ liệt kê đúng |
| `Pixelle/pixelle_video/services/remotion_render.py` | **Service cầu nối**: ShotPlan(+AssetManifest) → stage asset vào public/ → shell Remotion CLI → trả `{video_segment_path, duration}` | ✅ smoke-test |
| `Pixelle/pixelle_video/pipelines/commercial_vn.py` | Pipeline whole-film render qua bridge (Phase 1: ShotPlan→MP4) | ✅ import OK |
| `Pixelle/pixelle_video/service.py` | Wire `core.remotion_render` + pipeline `commercial_vn` (có **guard** không phá init) | ✅ import OK trong venv |
| `Pixelle/examples/velvet_shotplan.json` | Artifact contract ShotPlan mẫu (= output mà brain LLM sẽ sinh) | ✅ render được |

**Đã verify:**
- `npx remotion compositions` → `CommercialFilm` = **1411 frame** đúng = BrandFilm9 (frame math `calculateMetadata`: Σdur 1507 − Σtd 96).
- Still parity: CTA/combo/hook+karaoke generic **trùng khít** BF9.
- Service smoke-test: render still qua subprocess → file tồn tại, argv đúng.
- Luồng `--props`: override `theme.magenta`→teal + `shop`→"CERES x PIXELLE" → render đổi đúng ⇒ **ShotPlan ngoài lái render**.
- 2 class Python import sạch trong venv Pixelle (config load OK).

**Cách dùng (Phase 1):**
```python
core.pipelines["commercial_vn"](shot_plan=<dict>, task_id="velvet")   # hoặc shot_plan_path="examples/velvet_shotplan.json"
# concurrency=2 cho comp footage (BF9-grade); =4 chỉ cho comp toàn-ảnh
```

## 4 CONTRACTS (chốt theo code thật)
- **ProductBrief** (form Pixelle → brain): product/listing/assets/compliance (no_hard_price, origin "100% NGA", forbid efficacy).
- **ShotPlan** = `commercialFilmSchema` field-for-field (theme/shots[kind,src,grade,pills,dur,td,trans,content]/audio[narrationLines,bgm,cuts,flashes,sfx,karaoke]). Enum: kind∈footage|product|compare|ingredients|combo|cta; trans∈slideU|slideR|slideL|wipeR|wipeL|wipeU|fade; grade∈cool|warm|hook|glow. dur/td/at/s/e = frame nguyên @30fps.
- **AssetManifest** = bare filenames → service copy vào `remotion-composer/public/` (staticFile root).
- **RenderRequest** = `{composition, props:<ShotPlan>, out, concurrency, cwd}`.

## Pha sau (deferred — theo synthesis)
2. **Brain LLM**: nạp `skills/creative/commercial-video.md` làm prompt body (LLMService không có system-prompt arg) → sinh ShotPlan đúng compliance (TẦNG 7). Validate vs ShotPlan Velvet đã biết-đúng trước.
3. **Asset-gen**: rembg cutout + Pexels stock + **RunningHub i2v app CÓ PROMPT** (KHÔNG dùng Wan2.2 Speed `2069597091906801666` — dính "bẫy nhân vật": biến sản phẩm thành người) + VieNeu TTS + `gen_karaoke.py` (timing karaoke) → AssetManifest.
4. **Governance**: port cost_tracker (cảnh báo USD cho Seedance/Kling) + compliance blocklist + multi-agent reviewer làm cổng hard-gate trước render.
5. **Batch/async + history** qua FastAPI task manager (8 sản phẩm/lệnh).
6. **Cleanup**: rút BF8/9 thành defaultProps fixture của CommercialFilm + tách sub-component ra module chung (khi đã parity craft).

## Rủi ro đã khoá
- `calculateMetadata` phải trừ Σtd (transition overlap) — đã đúng (1411).
- staticFile chỉ resolve trong `public/` — service stage asset + ShotPlan dùng bare filename.
- Concurrency: comp footage chạy **=2** OK (kinh nghiệm session này; synthesis nói =1 là quá thận trọng/sai).
- bgm envelope hiện hard-code cho ~47s (1411f); video khác độ dài cần scale envelope theo duration (refinement Phase 2).
