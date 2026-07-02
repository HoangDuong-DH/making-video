---
name: commercial-video
version: "3.3"
description: >
  Động cơ tạo video quảng cáo (commercial) e-commerce cho thị trường Việt Nam.
  INPUT = data sản phẩm do NGƯỜI/TRÌNH DUYỆT cấp (Shopee/TikTok Shop CHẶN auto-scrape —
  đã verify 403). Cơ chế: dựng data sheet từ listing → phân tích bằng tầng tri thức
  (marketing science + behavioral psychology + brand + film craft + audio) → định hình
  brand personality → DERIVE kịch bản/tempo/màu/vibe/giọng đọc → sản xuất i2v từ ảnh thật
  + voiceover Việt → QC compliance VN. Brand-led, evidence-first, KHÔNG hardcode.
  Kích hoạt: "làm video bán hàng cho sản phẩm này", "commercial từ listing", "phân tích
  sản phẩm ra kịch bản video", "prompt video sản phẩm Veo/Kling/Seedance".
keywords:
  - commercial video, video bán hàng, product video, video quảng cáo, ad sản phẩm
  - data sheet, listing, review mining, VOC, screenshot listing, paste data, đọc listing
  - brand personality, Aaker, archetype, JTBD, positioning, category entry point, distinctive asset
  - Cialdini, social proof, scarcity, loss aversion, peak-end, AIDA, PAS, Fogg B=MAP
  - image-to-video, i2v, source-lock, Ken Burns, giữ nhãn, label fidelity
  - voiceover, giọng đọc, TTS Việt, Piper, ElevenLabs, sound design, nhạc nền
  - film grammar, shot size, camera movement, lighting, color theory, tempo, tension
  - Seedance, Veo, Kling, video_selector, claim compliance VN, trần claim
---

# COMMERCIAL VIDEO ENGINE v3.2 — từ data sản phẩm đến video bán hàng đỉnh (thị trường VN)

> **v3.2 changelog (build THẬT tdsc Cam Sả trên Remotion — gu chủ shop chấm khắt khe 1→5/10):**
> Thêm **TẦNG 9 — CRAFT THỰC CHIẾN**: thang "premium ≠ phèn", typography tiếng Việt (lineHeight ≥1.18 chống chồng dấu), chống slideshow (Ken-Burns mạnh + cut-punch + cắt momentum), composite-mist (bản Remotion của 5-B3-B), đồng bộ voice per-shot, thực tế chi phí AI (RunningHub coin-only mềm / app preset nhân vật / Seedance USD), offer/CTA premium + bỏ-giá-CTA. File thật: `remotion-composer/src/BrandFilm3.tsx` (narrative), `BrandFilm4.tsx` (FLASH).
>
> **v3.1 changelog (dựa trên TEST THỰC TẾ, không phải lý thuyết):**
> - Shopee CHẶN auto-scrape: `get_pc` → 403, `get_ratings` → 403, trang SPA fetch → rỗng.
>   → TẦNG 1 viết lại: data do NGƯỜI/TRÌNH DUYỆT cấp. Bỏ ảo tưởng "link → video".
> - Thêm **TẦNG 4.5 (Âm thanh & giọng đọc)** — đòn bẩy chất lượng #1 ở VN, v3.0 bỏ sót.
> - Thêm **TẦNG 5.0 (Kiểm soát)** — ranh giới agent-vs-người, checkpoint duyệt, ước tính chi phí.
> - Model: ưu tiên **selector**, không hardcode tên (model đổi liên tục).
> - Đã verify: chế độ "người cấp data" CHẠY ĐƯỢC end-to-end (case Sả Chanh: ảnh thật + brief tay).

## TRIẾT LÝ
Đỉnh cao = HIỂU SÂU input + GHÉP ĐÚNG tri thức + DERIVE linh hoạt, không công thức.
Tri thức học thuật ở đây là DAO MỔ để khai thác input, KHÔNG phải huy chương để
trưng. Mỗi framework chỉ xuất hiện khi nó trả lời một câu hỏi thật; không tải được
quyết định thì bỏ. Quy tắc vàng: EVIDENCE-FIRST · DERIVE, DON'T HARDCODE.

## TẦNG 0 — LUẬT KỸ THUẬT BẤT BIẾN (đúng/sai, không phá)
1. PRODUCT THẬT > AI vẽ: cảnh có sản phẩm/nhãn → ảnh gốc + source-lock.
2. i2v = MOTION-ONLY: chỉ tả chuyển động + "keep exactly as source"; Reference cao,
   Creativity thấp; không tả lại chủ thể.
3. COMPLIANCE-FIRST: quét mọi claim theo luật ngành + nước sở tại; nghi → hạ + flag.
4. CHỮ = bake hậu kỳ (model KHÔNG render text — verify qua seedance/veo prompting guide).
5. SURGICAL: sửa đúng cảnh/đúng trường, không viết lại cả bộ.
(Đây là luật kỹ thuật. Kịch bản–tempo–màu–vibe–giọng là SÁNG TẠO → luôn derive.)

## TẦNG 1 — THU THẬP DATA (REALITY: người/trình duyệt cấp) [đã verify]
> ⚠️ Shopee/TikTok Shop/Lazada CHẶN truy cập tự động (anti-bot: header ký bằng JS + cookie +
> fingerprint). `get_pc`/`get_ratings` server-side → **403**. ĐỪNG phí lượt gọi. Lấy data qua
> 3 đường (ưu tiên từ trên xuống):

### 1A. Nguồn data (chọn cách khả thi nhất theo bối cảnh)
- 🟢 **Người dán / screenshot** (MẶC ĐỊNH, chạy ngay): user paste tên·giá·đã bán·mô tả·biến thể
  + 5-10 review nguyên văn; HOẶC gửi screenshot listing/review → agent OCR/đọc ảnh; HOẶC user
  tải ảnh sản phẩm về 1 thư mục → đưa đường dẫn. *(User thường LÀ chủ shop → có sẵn hết data.)*
- 🟡 **Chrome extension** (claude-in-chrome): điều khiển trình duyệt ĐÃ ĐĂNG NHẬP của user mở
  trang Shopee → đọc DOM/text (dùng session thật → qua anti-bot). Cách "auto" DUY NHẤT khả thi.
- 🔴 **Shopee Open Platform API** (chính thức): chỉ khi user là seller + đăng ký app + auth OAuth.

### 1B. Data sheet bắt buộc (ARTIFACT — ghi rõ CONFIRMED / SUY LUẬN / CẦN VERIFY)
giá + phân khúc · #review + phân bố sao + khách KHEN/CHÊ gì (nguyên văn) · có ảnh review?
(proof độ chín của listing) · công dụng + biến thể · ảnh gốc nào dùng được · claim shop tự ghi
(soi số liệu thổi phồng) · đối thủ cùng category.
> Cấm bịa persona/insight. Neo bằng review THẬT; thiếu data thì NÓI thiếu, KHÔNG bịa tiếp.

## TẦNG 2 — TRI THỨC PHÂN TÍCH (gắn mỗi framework vào 1 câu hỏi)
| Bước | Framework (dùng có chọn lọc) | Trả lời câu hỏi | Output |
|---|---|---|---|
| Job thật | JTBD (Jobs-to-be-Done) | Khách "thuê" sản phẩm để làm gì? | 1 câu job lõi |
| Tiếng khách | VOC / review mining | Họ dùng TỪ NGỮ gì, đau gì, sướng gì? | từ vựng + insight |
| Phân nhóm | Behavioral/needs segmentation | Ai mua, theo nhu cầu nào (không chỉ nhân khẩu)? | core + dải rìa |
| Tính cách | Aaker 5 dims + Jung archetype | Thương hiệu này là "người" thế nào? | personality + 3-5 tính từ |
| Định vị | Positioning + Category Entry Points + Distinctive Assets (Ehrenberg-Bass) | Chiếm chỗ nào trong đầu khách? dễ nhớ/dễ mua sao? | định vị + tài sản nhận diện |
> Output Tầng 2 = "creative brief" 1 trang. MỌI quyết định Tầng 4 phải truy ngược
> được về đây (audit trail). Đây là lớp dùng học thuật để HIỂU, không phải để áp.

## TẦNG 3 — TÂM LÝ THUYẾT PHỤC (thiết kế thông điệp, chọn đòn hợp personality)
- Cialdini ×6 (social proof · scarcity · authority · liking · reciprocity ·
  commitment) → chọn 1-2 đòn cho trust/CTA. Mass VN: social proof + scarcity mạnh.
- Prospect theory / loss aversion (Kahneman-Tversky) → khung "mất" cho Agitate.
- Peak-End rule → dồn nguồn lực vào CAO TRÀO + KẾT (CTA), không dàn đều.
- Fogg B=MAP → CTA phải dễ làm (motivation × ability × prompt): "Thêm vào giỏ" + giá rõ.
- AIDA / pattern-interrupt / 3-second rule / mere-exposure → 3s đầu giữ chân.
(Chọn theo brand personality + thị trường; không nhồi hết.)

## TẦNG 4 — DERIVE SÁNG TẠO (từ brief Tầng 2-3, KHÔNG mặc định)
Mỗi mục ghi "vì personality/insight là X nên chọn Y":
### 4A. Story framework (thư viện, chọn 1)
PAS · AIDA/Hook-Show-Prove-CTA · Hero-product-reveal (bùng nổ) · Lifestyle/Day-in-life ·
Demo/Before-after/So-sánh · Storytelling cảm xúc · Negate-the-premise (đi ngược ngành).
### 4B. Tempo & tension (film montage/rhythm)
Khớp NĂNG LƯỢNG brand: tĩnh/êm · động/bùng nổ (beat-driven) · sóng giải-toả (căng→thả).
Nền mass-feed: 3s tắt-tiếng vẫn hiểu · nhịp thở ở khoảnh khắc sản phẩm · giá/5★ hiện sớm ·
KHÔNG giả "review thật" nếu thị trường nhạy AI.
+ **HOOK BANK 3s** (VN TikTok/Shopee — chọn theo personality, GEN 2-3 BIẾN THỂ để A/B):
  giá-sốc · before/after tức thì · câu-hỏi-đau ("Bếp còn ám mùi tanh?") · phủ-định-ngành ·
  demo-tức-thì · "bí mật của mẹ bỉm" · con-số-gây-sốc. → Test bằng retention 3s, KHÔNG phán đoán.
### 4C. Màu & ánh sáng (color theory + film lighting)
Khớp CẢM XÚC brand: ấm/gần gũi · sang/low-key/ánh kim · thuần khiết/airy · trẻ/pop ·
mộc/tông đất. Đường giải-toả màu warm↔cool. Lighting: motivated, 3-point, high/low-key.
### 4D. Ngôn ngữ điện ảnh (film grammar + Gestalt)
Shot size · camera movement · lens · focal point/negative space/bố cục Gestalt →
chọn theo vibe. "Có hồn không vô tri": chủ thể khoá nhãn, THẾ GIỚI quanh nó sống dậy
theo đúng personality (hương→hương cuộn; tech→năng lượng; đẹp→ánh sáng/chất liệu;
mộc→gió/nắng/nước). Mượn linh hồn reference rồi DỊCH sang ngôn ngữ sản phẩm
(không copy footage đối thủ — chỉ học cấu trúc/nhịp/vibe).

## TẦNG 4.5 — ÂM THANH & GIỌNG ĐỌC (đòn bẩy chất lượng #1 ở VN — derive theo personality)
> Mass-feed VN sống nhờ GIỌNG ĐỌC. Bỏ qua = mất nửa sức mạnh (bài học thực chiến).
- **VOICEOVER**: viết lời đọc TỪ VOC (dùng chính từ ngữ khách nói trong review) → giọng Việt
  khớp personality (mẹ-bỉm ấm · trẻ-năng-động · chuyên-gia tin cậy). Đọc SỐ tự nhiên:
  "97.999đ" → "chín mươi bảy nghìn"; chọn giọng vùng miền (Bắc/Nam) theo nhóm khách.
  Tier: **Piper** (free, offline) cho draft & test; **ElevenLabs/Google TTS** cho bản final tự nhiên.
- **NHỊP**: câu CTA rơi ĐÚNG cảnh CTA (peak-end); nhịp đọc khớp tempo 4B; 3s đầu hook bằng giọng.
- **NHẠC**: BPM theo năng lượng brand; royalty-free (tránh bản quyền — strike trên sàn/TikTok);
  duck −12 LUFS dưới giọng; fade in/out.
- **SFX diegetic**: xịt · giọt nước · lá sột soạt · "ting" → đặt đúng "nhịp thở sản phẩm".
- **PHỤ ĐỀ** bake SONG SONG giọng (mass-feed xem tắt tiếng vẫn hiểu — BẮT BUỘC).

## TẦNG 5.0 — KIỂM SOÁT (trước khi đốt tiền & thời gian) [bắt buộc]
- **RANH GIỚI AGENT vs NGƯỜI** (ghi rõ ai làm gì, không mập mờ):
  - AGENT tự làm: thu thập/đọc data, phân tích Tầng 2-3, derive Tầng 4-4.5, viết prompt, gọi
    API gen (NẾU có key), dựng bằng Remotion/ffmpeg, voiceover Piper, QC khung hình.
  - NGƯỜI làm tay: cấp data (Tầng 1), thao tác CapCut tách-lớp/blend (5-B3·B), xác nhận listing
    & claim, quyết định cuối.
- **2 ĐIỂM DUYỆT bắt buộc**: (1) chốt CREATIVE BRIEF (Tầng 2-3) trước khi sản xuất; (2) duyệt 1
  SAMPLE shot/clip trước khi batch toàn bộ.
- **COST ESTIMATE** trước khi gen (báo user): #cảnh i2v × giá tier hiện hành (vd Fast ~$1.2/5s,
  Std ~$3/10s) = tổng/video. Product shot = Ken Burns (0đ) để tiết kiệm tối đa.

## TẦNG 5 — SẢN XUẤT (cơ chế ổn định) [thực chiến]
B1. Ảnh: ảnh gốc Shopee thường là banner CÓ CHỮ → crop bỏ headline ra keyframe sạch cho cảnh
   product; GEN cảnh môi trường, dán 1 ảnh gốc làm COLOR REFERENCE để khớp tông.
B2. Motion: product = Ken Burns / i2v lock; môi trường = i2v. QC nhãn TỪNG cảnh.
B3. **GIỮ NHÃN MÀ CÓ HỒN** (then chốt): A) i2v cả khung → QC + render 2-3 lần; HOẶC
   B) **TÁCH LỚP CapCut** (người làm): chai thật (Ken Burns) lớp dưới + overlay hiệu ứng nền đen
   blend Screen/滤色 lớp trên → nhãn an toàn 100%. Cảnh có MẶT NGƯỜI: đừng i2v mặt (méo) →
   ảnh thật + Ken Burns; người để xa/blur.
B4. Ghép: CapCut/Remotion đúng tỉ lệ đích; bake caption (bản địa) + voiceover (Tầng 4.5) + nhạc.
### Khung PROMPT 5 tầng (mọi cảnh; model không lỗi logic; tham khảo skills/creative/prompting/*.md)
global(sản phẩm·tỉ lệ·phong cách·màu·compliance·"chữ bake hậu kỳ") · scene[N|giây|mục đích]
· source-lock(cảnh product) · motion(tả chuyển động) · camera(movement·focus·lens) ·
lighting · negative. Caption + voiceover tách riêng.
NEGATIVE nền: redraw/replace product, label/text change, gibberish, warped product, hands,
faces, insects, fast motion, flicker, morphing, watermark, plastic, cgi (+ distorted face/
deformed hands nếu có người; + claim cấm của ngành).

## TẦNG 6 — NỀN TẢNG & MODEL (ưu tiên SELECTOR — đừng hardcode, model đổi liên tục)
- Tỉ lệ: Listing Shopee 1:1 ≤1280 (xuất 1080²), 10-60s, ≤30MB, MP4 H.264. Feed/TikTok/Reels
  9:16 1080×1920. Làm MASTER 1:1 cho listing rồi xuất 9:16.
- MODEL: KHÔNG gọi tên cứng. Mô tả NHU CẦU, để `video_selector`/registry chọn cái tốt nhất hiện có:
  "cảnh môi trường rẻ → tier Fast" · "giữ nhãn/hero → model giữ-chữ tốt nhất" · "cần audio đồng bộ
  → model native-audio" · "giữ sản phẩm từ ảnh → reference-to-video". (Cấu trúc prompt từng model:
  xem `skills/creative/prompting/{seedance,veo,kling,sora,ltx}-prompting.md`.)
- TIẾT KIỆM: product = Ken Burns (0đ) · chỉ i2v cảnh CẦN motion · draft tier Fast · lock seed
  rồi mới nâng Std · free/trial tier để test trước.

## TẦNG 7 — TRẦN CLAIM VN [thực chiến, bắt buộc]
Luật Quảng cáo + BVQLNTD: CẤM "diệt/100%/diệt khuẩn/khử trùng/an toàn tuyệt đối/chữa".
Số liệu "đã bán/X người tin dùng" phải KHỚP thực tế listing (không thì bỏ → rủi ro QC sai
sự thật). Hàng food/herbal cần công bố sản phẩm; claim hiệu quả phải có cơ sở/kiểm nghiệm.
Dùng: "hỗ trợ/gốc thực vật/dịu nhẹ/khử mùi/an toàn cho bé & cả nhà". Nghi → hạ + flag.

## TẦNG 8 — NGHIỆM THU ("đỉnh cao" = qua hết)
- [ ] 3s tắt tiếng vẫn hiểu vấn đề
- [ ] nhãn/chữ sản phẩm KHÔNG méo · [ ] không gibberish
- [ ] giọng đọc rõ, khớp nhịp, số đọc tự nhiên · [ ] nhạc không lấn giọng, không dính bản quyền
- [ ] caption không bị UI che · [ ] không tay/mặt dị dạng
- [ ] đúng trần claim, không số liệu thổi phồng · [ ] giá/rating đúng listing
- [ ] story/tempo/màu/vibe/giọng KHỚP brand personality (Tầng 2) và truy ngược được về review thật
- [ ] đúng thời lượng, ≤30MB
> Test ground-truth thật = tỉ lệ xem hết + CTR + chuyển đổi TRÊN SÀN, không phải "đẹp".

## CƠ CHẾ TÁI DÙNG (50 brand, 1 engine)
Đầu vào mỗi SKU = 1 data sheet (Tầng 1). Tầng 0 + 2→8 GIỮ NGUYÊN; brand personality (Tầng 2) tự
khác → output (story/tempo/màu/vibe/giọng/claim) TỰ ĐỘNG khác. Một động cơ → n thương hiệu,
mỗi cái một tính cách riêng, tất cả neo trên dữ liệu THẬT của chính listing đó.

## TẦNG 9 — CRAFT THỰC CHIẾN (v3.2 · build tdsc Cam Sả, đã verify trên Remotion)
> Bài học CỤ THỂ từ lần dựng thật (`BrandFilm3` narrative / `BrandFilm4` "FLASH" trong `remotion-composer/`). Chủ shop chấm KHẮT KHE; điểm chỉ lên khi sửa ĐÚNG lỗi được nêu tên, không phải "polish chung".

### 9.1 Thang "PREMIUM ≠ PHÈN" (gu chủ shop — đòn bẩy cảm-giác-pro lớn nhất)
- PHÈN (tránh): sunburst cam xoay cho "-50%"; thanh đỏ flash-sale chói làm nền chính; chip trắng đặc bóng nặng; đỏ+cam+xanh chói cùng lúc; khoảng trống chết.
  - NGOẠI LỆ: tag "⚠ BÁO ĐỘNG" ĐỎ cho khoảnh khắc đau/nguy (gián·kiến) thì GIỮ đỏ — đỏ-cảnh-báo hợp lý; chỉ đỏ-spam-giảm-giá mới phèn.
- PREMIUM: palette gắn kết (Cam Sả = xanh đậm + vàng gold + kem); giá = chữ vàng LỚN làm chủ đạo + giá gốc gạch ngang + divider mảnh; chip kính/viền mảnh (rgba(255,255,255,0.14) + viền 0.55); sản phẩm mờ phía sau lấp khoảng trống; **GradeOverlay** (vignette + wash soft-light + film grain ~0.08 + bloom) phủ toàn phim.

### 9.2 Typography tiếng Việt (lỗi "chồng chữ" khó đọc)
Dấu thanh chồng trên/dưới glyph → dòng sát là dấu đè nhau. Heading nhiều dòng `lineHeight ≥ 1.18` (KHÔNG 1.0-1.04); 1 dòng lớn ≥1.1. Caption word-pop wrap: row-gap ≥12px (`gap:"12px 16px"`, KHÔNG 2px), maxWidth ~920. Tên/caption KHÔNG đè thân chai → để TRÊN/DƯỚI; hero zoom chai nhỏ→~60% khung + lifted, tên ở đáy.

### 9.3 Chống slideshow (mỗi khung phải động)
Ken-Burns mạnh liên tục (scale 1.04→1.22, dịch 42px — 10% là vô hình); push liên tục cho shot graphic nền tĩnh; **cut-punch** (scale 1.035→1 trong 7f) mỗi cú cắt; cắt **momentum** (slide/push), fade chỉ 1-2 beat mềm — tan-mờ-khắp-nơi = "slideshow".

### 9.4 Composite-mist (free "sản phẩm đang xịt", THẮNG AI free) — bản Remotion của 5-B3-B
Cutout chai sắc nét (rembg) + clip khói/mist THẬT (Pexels white-on-black) blend `mixBlendMode:"screen"` ở vòi, opacity ramp, **2 lớp lệch** (1 lớp `scaleX(-1)`, `startFrom` khác). Xử lý mist NHẸ: `eq=contrast=1.22:brightness=-0.02` — KHÔNG crush curves kẻo khói biến mất. Sắc nét + motion thật, không softness AI.

### 9.5 Đồng bộ voice (narrative, "mượt không cục bộ")
Viết 1 kịch bản LIỀN MẠCH → chia N câu (1/shot) → gen từng câu (VieNeu venv `openmontage\vieneu\.venv` — relative studio root) → đo giây → `dur_shot = lead 8f + frames_câu + tail 14-30f` → đặt Audio tại `start_shot+8`. `start_i = Σdur[0..i-1] − Σtd[0..i-1]`; tổng = Σdur−Σtd → set Root `durationInFrames`. Số đọc thành CHỮ. Audio in-comp: bgm duck dưới giọng + whoosh tại cut.

### 9.6 Thực tế chi phí AI (đã test RunningHub — bổ sung Tầng 5.0/6)
i2v free coin-only QUÁ MỀM (Wan-lightning → chủ shop bác); app "Wan2.2/LTX all-in-one" = preset NHÂN VẬT (biến chai thành người mẫu) → vô dụng cho sản phẩm. Seedance/Kling = USD thật (~$3/lần; chủ shop $0 USD). → Ưu tiên composite-mist (9.4); chỉ Seedance khi chủ shop nạp tiền. API: OpenAPI v2 Bearer (upload→run→query); node-id ở trang "API call".

### 9.7 Offer/CTA premium (chủ shop chốt)
Offer: nền xanh-gradient + chai mờ sau + vignette; nhãn "ƯU ĐÃI HÔM NAY" viền gold; "GIẢM 50%" gold; giá gốc gạch + giá vàng LỚN; chip viền mảnh. KHÔNG sunburst/đỏ-chói. CTA: chủ shop BỎ giá → "Hàng chính hãng · Freeship · **Hoàn tiền 14 ngày**" + nút "Đặt mua ngay" (không giá). Số thật: Cam Sả size **100/250/500ml**; "**8 sự lựa chọn — mỗi loại 1 công dụng + 1 hương đặc trưng**".

### 9.8 Render gotchas
Nhiều OffthreadVideo + `--concurrency=2` → crash worker → dùng `--concurrency=1`. Transition phải inline trực tiếp trong `TransitionSeries`. `file_upload` trình duyệt chỉ nhận file trong session → upload RunningHub qua API (PowerShell curl).

> Liên quan: `creative/typography.md`, `creative/sound-design.md`, `creative/broll-planning.md`, `creative/video-gen-prompting.md`, `core/remotion.md`, `core/color-grading.md`.

## TẦNG 10 — NATIVE-KOC & DATA-DRIVEN (v3.3 · build Velvet/Serum/Aloe, chủ shop chấm khắt khe v1→v6)
> Bài học từ 3 sản phẩm thật (kem tẩy lông Velvet, serum Retinol Beauty Visage, nước tẩy trang Eveline Aloe). Style **brand-template (CommercialFilm) bị chấm 4/10** → pivot sang **NATIVE-KOC** (như review người thật) thì lên 7-8. Comp: `remotion-composer/src/NativeReel.tsx` (data-driven) + `SerumReel/AloeReel/ReviewReel` (bản hand-code gốc).

### 10.1 Native-KOC > brand template (đòn bẩy chuyển đổi lớn nhất)
KOC tự kể trải nghiệm (HOOK→PAIN→DEMO→VALUE→INGREDIENTS→USP→TRUST→CTA) thắng "quảng cáo bóng bẩy". Arc theo **insight listing**: serum = "fear-first" (gỡ nỗi sợ retinol NGAY sau hook, trước features); micellar = "phản bội" (thứ đáng lẽ chăm da lại tra tấn da). Phân tích 8 ảnh listing bằng **multi-agent workflow** (vision agents đọc full-res → title/USP/POD, tone/mood/touching, image-order-arc, ref-video technique → synth) trước khi dựng.

### 10.2 VieNeu SAMPLE-RATE TRAP (bug tốn cả buổi — QUAN TRỌNG NHẤT)
`v.sample_rate == 48000`. LUÔN ghi bằng `v.save(audio, path)` (dùng 48000) hoặc `sf.write(path, a, v.sample_rate)`. **NEVER `sf.write(path, a, 24000)`** → ghi 48k mẫu vào file 24k → phát **2× chậm + thấp 1 quãng tám ("trầm và slow")**; atempo KHÔNG sửa được (đổi tempo không đổi pitch). **Self-test**: chars/giây nên ~11-17 cho tiếng Việt tự nhiên; ~7-9 = dính bug SR. Voice: Trúc Ly **emotion="cheerful"** (sống động) > "natural" (nghe máy). Lời VO viết **LIỀN MẠCH** (nối "Xong mình…/Hay nhất là…/À mà…") — câu ngắn rời rạc = "cụt".

### 10.3 Theme: tránh "chói" + sản phẩm phải NỔI
Nền SÁNG (mint-trắng) làm sản phẩm SÁNG/trong (chai frosted, micellar) **chìm + chói** → chủ shop bác. Dùng nền ĐẬM (deep purple/emerald gradient) → phần sáng của chai bật lên. **Màu = ngôn ngữ thiết kế**: beat TRUST **đổi tông hẳn** sang vàng-gold/EU (báo "giờ nói chuyện nghiêm túc về thật-giả"). Footage grade hơi tối + tint theo theme. Chai: filter `brightness(0.95) saturate(1.05)` — đừng dim quá (0.88 = xỉn) cũng đừng để chói.

### 10.4 Cutout sản phẩm (rembg) — các bẫy thật
- Nền TRẮNG → rembg `isnet` dễ, sạch. Nền LAVENDER/cùng màu chai frosted → **rembg THẤT BẠI** (chai trong lẫn nền) → dùng crop chữ nhật + feather, hoặc nhờ chủ shop ảnh nền trắng.
- File "trong suốt" có thể là **caro VẼ CHẾT vào RGB** (không có alpha) → kiểm `img.mode`; nếu RGB thì `.convert("RGB")` rồi rembg.
- Viền fringe/răng cưa → cv2 **giữ component lớn nhất** + `erode` 2-3px + GaussianBlur alpha. Upscale 2× (Lanczos) + UnsharpMask nhẹ cho NÉT (đừng quá tay = "vỡ").

### 10.5 Layout sản phẩm (lỗi "crop sai / quá nhỏ")
Sticker đầu scene đặt `top` TUYỆT ĐỐI, đừng để **đè nắp chai** (đẩy chai xuống `yoff` bớt âm). Chai phải **prominent**: hero ~1000px; beat phụ ≥500px (đừng 360 = "quá nhỏ"). `Sticker` là `position:absolute` theo `top` — **đừng bỏ trong flex container** mong flex đặt (nó bay lên đỉnh màn hình). Chữ trên/dưới chai, không đè thân.

### 10.6 Chống "khựng" + nhịp
Hard-cut giữa scene = "khựng khựng". Dùng **crossfade**: mỗi scene `<Sequence durationInFrames={dur+OV}>` + fade-in opacity `OV≈12f` (scene trước kéo dài OV nằm dưới). Footage **người CHÂU Á** cho target VN (Pexels keyword "asian" KHÔNG lọc tốt → tải về soi mặt mà chọn). Chữ on-screen **HOA đồng bộ mỗi scene** (1 là hoa hết, 1 là thường hết — review giữ thường = chân thực). Thời lượng đích ~**30-45s** (chủ shop thích gọn).

### 10.7 DATA-DRIVEN (1 engine → n sản phẩm) — hoàn tất tích hợp Pixelle×OpenMontage
`NativeReel.tsx` = 1 comp nhận props `{theme, bottle, bgm, beats[]}`; beat types: footageCaption|painList|productChips|valueCards|ingredientMacros|steps|trust|reviews|cta|comboBottles. **Sản phẩm mới = 1 file data** (`src/data/<sp>Data.ts` hoặc dict Python), KHÔNG code comp mới. Chạy qua bridge: `RemotionRenderService.render_sync(data, composition="NativeReel", asset_manifest=...)` — đường Python ở `pixelle_video/pipelines/native_koc.py` (đổ dict ra MP4). Đây là cách nối **style tốt** vào pipeline JSON (trước đây pipeline chỉ chạy CommercialFilm = template 4/10).

### 10.8 QA TỰ ĐỘNG (từ phân tích 3 repo NarratoAI/moviepy/video-use — diệt vòng lặp render)
Verdict (đọc code thật): **moviepy SKIP** làm thư viện (bản cài 1.0.3 lệch API v2 + kéo imageio-ffmpeg đụng subprocess-ffmpeg) → mọi ý tưởng đều có bản ffmpeg sẵn có; **video-use** là SKILL edit-bằng-LLM → lấy PATTERN (QA filmstrip + Hard Rules + subtitle-áp-cuối), không gộp Scribe/HyperFrames/Manim/yt-dlp (lệch stack); **NarratoAI** = app LLM→video (tham khảo material-matching). Đã build `pixelle_video/services/qa.py` (mirror trong `integration/`):
- `check_render_rules(data)` — lint **fail-OPEN** chạy TRƯỚC render trên NativeReel data: **sticker đè nắp chai** (cap_top vs sticker), **VO vượt beat** (ffprobe vo vs dur), **badges>3**, headline tràn width, **thiếu asset**. Bắt đúng các lỗi khiến hôm nay render lại 6 lần — self-tested (clean=0 warn, broken=3 warn, không raise).
- `verify_audio(mp4)` — ffmpeg `volumedetect`+`silencedetect`: `{has_audio, mean/peak dBFS, clipping, silent_ratio, audio_ok}`. Cái KHÔNG nghe được vẫn verify bằng máy (NativeReel_brain.mp4: 48kHz, -16.8dB, no-clip, audio_ok). Zero dep mới.
- `beat_filmstrip(mp4, beats)` — 1 frame/beat → contact sheet cho vision-agent duyệt go/no-go.
Gate: `native_koc.render_native_checked()` (rules trước → render → audio+filmstrip sau, trả `qa_ok`). Brain→LLM thật: `brief_to_native.make_llm_complete(core)` (Gemini OpenAI-compat, cần key). **Quy trình mới**: author data → `check_render_rules` (sửa nếu warn) → render → `verify_audio` → ship. Từ ~6 vòng xuống ~1-2.

> Liên quan (wiki-link — xem `docs/memory-glossary.md`): `[[serum-retinol-video]]`, `[[vieneu-tts]]` (SR trap), `[[match-listing-visual-identity]]`, `[[pixelle-openmontage-integration]]`.

---
## TẦNG 11 — STANDARDS (2026-07, bổ sung — KHÔNG thay các tầng trên)
- **NO HARDCODE** (rules/lists/design). 2-layer: primitive/floor TẤT ĐỊNH + judge/composer SEMANTIC grounded trong skills. Position = hàm của layout-system (flex/grid + safe-zone), KHÔNG literal px. Transition = chọn theo content qua `transitions.py` selector (opening=fade-black · same-role=cut · section=fade-black · high-energy=zoom · topic=dissolve · override-able), KHÔNG 1-crossfade `OV=12`. → `docs/superpowers/specs/2026-07-01-adaptive-design-architecture.md`.
- **TASTE GUARDRAIL (anti-AI-slop)** = `docs/superpowers/specs/taste-guardrail.md`: cấm font/motion/layout "AI-tell"; **motion-must-be-motivated**; **density có TRẦN (tiết chế > nhồi)**; variety transition/layout. Áp ở: `editor_critic.py` (có) + art-director composer P2 + design-lint trong `qa.py` P4.
- **SUPERPOWERS method** (`external_repos/superpowers`): brainstorm → spec → plan → **TDD (test đỏ trước)** → **verify bằng BẰNG CHỨNG** → subagent-review → finish-branch. Cổng "done" = `verify.ps1` XANH.
- **COMPLIANCE = SEMANTIC** (`compliance.py`): thin floor + LLM judge theo NHÓM claim (grounded `NĐ 342/2025 + TT06/ASEAN`, `docs/superpowers/specs/2026-07-01-compliance-rubric.md`) — KHÔNG deny-list cứng; đã LIVE trong `editor.finalize`. Luật đổi liên tục → chấm theo nhóm, đừng hardcode số điều/từ.
- Dự án gom tại **`D:\KOC-Video-Studio`**; path portable qua `pixelle_video/paths.py`. Entrypoint agent: `CLAUDE.md` + `START_HERE.md`.

---
## TẦNG 12 — RECALIBRATION 2026-07-02 (bổ sung — SUPERSEDE vài kết luận TẦNG 10)
- **Bar gu của shop = v16 bold-rich** (headline 2 tông + icon + thẻ + pill): user chấm template "PNG cutout dán nổi + HOA to + stroke đen dày" chỉ **4/10** → đừng quay lại kiểu đó; bản clean-minimal (captionClean/mist) cũng bị 4/10 → clean/editorial chỉ là TUỲ CHỌN khi listing yêu cầu. Đọc `.claude/skills/video-taste/SKILL.md` **§0.5** (3 mode gu + anti-pattern) trước khi dựng.
- **SUPERSEDE:** verdict "Native-KOC lên 7-8" (TẦNG 10) và mẹo **10.6 "crossfade `OV≈12` mọi scene"** đã LỖI THỜI — transition giờ được **author tự động** qua `transitions.py` selector + engine per-beat, wired trong `editor.finalize` (**P1 DONE**). Đừng hardcode 1 kiểu crossfade nữa.
- **Glyph tiếng Việt (bẫy font):** Montserrat rớt Ẫ/Ề/Ằ khi HOA; **Be Vietnam Pro CŨNG rớt Ẫ→Ã, Ỉ→Í khi HOA**. Fix hiện tại = outline bằng **text-shadow (không stroke)** + **NÉ 2 glyph đó trong copy**; QA tự bắt qua `taste_critic._FRAGILE_GLYPHS` trước render.
