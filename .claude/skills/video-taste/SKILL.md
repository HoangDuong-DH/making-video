---
name: video-taste
description: Anti-AI-slop taste for KOC/Shopee product videos (VN cosmetics). Read the listing first, set variance/energy/density dials, avoid video "AI-tell" defaults, match THAT listing's identity. Invoke before authoring or critiquing any VideoPlan or render. Adapts Leonxlnx/taste-skill to video.
---

# video-taste — gu + chống AI-slop cho video KOC (Shopee VN, mỹ phẩm Nga/EU)

> Bản chuyển thể của `taste-skill` (frontend) sang VIDEO. Mọi luật đều **contextual**: **đọc listing trước, chỉ rút cái hợp**. Đây là RUBRIC cho `taste-critic` gate (#2) và cho Bộ não khi soạn VideoPlan.

## 0. LISTING READ (đọc trước khi dựng — như "Brief Inference")
Suy ra từ **chính listing** (đừng nhảy vào tông mặc định):
- Loại sản phẩm (tẩy trang / serum / kem / SPF…), xuất xứ (Nga/EU = **nguồn gốc**, không phải hiệu quả).
- **Tông bộ ảnh CỦA listing đó** (palette, mood) → **match nó** ([[match-listing-visual-identity]], xem `docs/memory-glossary.md`).
- Audience: feed Shopee VN xem **tắt tiếng** → **subtitle-VO nhỏ mọi cảnh** (feed tắt tiếng vẫn hiểu) — còn **HEADLINE overlay lớn thì tiết chế**, không phải cảnh nào cũng cần. Ràng buộc luật QC mỹ phẩm VN.
- Xuất **một dòng "Video Read"**: *"Đọc như: [sản phẩm] cho [audience], tông [palette/mood theo listing], nghiêng [arc/energy]."* Mơ hồ → hỏi ĐÚNG 1 câu, không đoán bừa.

## 0.5 CHUẨN GU — ground-truth từ `openmontage/remotion-composer/out/ref` (QUAN TRỌNG NHẤT)
Học từ ref thật user cung cấp. Có **3 mode gu cao**, chung một tinh thần: **craft + tiết chế + thật + chữ tối giản + palette đồng nhất**.
1. **AI-cinematic cao cấp** (montage Best Giori): mỗi shot là 1 khung *bespoke* — product macro có **nước/phản chiếu/bokeh/khúc xạ thật**, B-roll nguyên liệu đẹp (gel, hạt, texture), chân dung **cảm xúc thật** (lo lắng → rạng rỡ). Palette sage/cream xuyên suốt = MỘT bộ phim.
2. **UGC thật** (ref3 chống nắng): tay cầm sản phẩm, **ánh sáng tự nhiên**, bokeh cây — **bao bì tự nói, gần như KHÔNG overlay chữ**.
3. **Editorial sạch** (ref7 Lemonade): model đẹp mộc, wordmark nhỏ, headline **Title Case thanh mảnh**, tương phản cao, **nhiều khoảng thở** — KHÔNG HOA-đè, KHÔNG stroke dày, KHÔNG gold-chrome.

**⛔ ANTI-PATTERN "template KOC AI-slop" (chính là lỗi khiến Aloe v3 chỉ 4/10 — TUYỆT ĐỐI TRÁNH):**
- **Chai/sản phẩm dạng PNG cutout dán nổi** trên footage stock mờ → thay bằng footage **cinematic/thật** (sản phẩm trong bối cảnh, macro, tay cầm).
- **HOA to + stroke đen dày + slab "hot" gold + underline TRÊN MỌI shot** → đây là dấu hiệu AI-slop rõ nhất. Ưu tiên **Title Case / chữ thanh, ít shot có headline, để hình tự nói**.
- Footage stock generic, thiếu chiều sâu → cần reflection/bokeh/ánh sáng thật, hoặc AI-gen bespoke.
- Nhồi chữ mọi cảnh, thiếu khoảng thở → **tiết chế**: nhiều shot KHÔNG cần chữ.
> Nguyên tắc vàng: **"để hình ảnh nói, chữ chỉ điểm xuyết"** — ngược với template hiện tại (chữ hét, hình làm nền).

**Bar của shop hiện tại = v16 bold-rich** (headline 2 tông + icon + thẻ + pill) — user chấm bản clean-minimal 4/10; clean/editorial (captionClean/mist) là TUỲ CHỌN trong engine, chỉ dùng khi listing yêu cầu.

## 1. BA DIAL (đặt sau Video Read; mọi quyết định layout/motion/density bị gate bởi đây)
- **`SHOT_VARIANCE: 6`** (1 đối xứng đều → 10 phá cách): đa dạng shot-type/khung, **KHÔNG mọi shot căn giữa giống nhau**.
- **`MOTION_ENERGY: 6`** (1 tĩnh → 10 điện ảnh): nhanh nhưng **có ĐỘNG CƠ**; transition đa dạng (cut/dissolve/slide/wipe/zoom/fade_black), **CTA lắng** (fade_black).
- **`VISUAL_DENSITY: 4`** (1 tối giản → 10 nhồi): caption ngắn (**≤12 từ**), ít pill, **tiết chế > nhồi**.

Dial inference: sang trọng/premium → 6–7 / 5–6 / 3 · trẻ/năng động → 7–8 / 7–8 / 4 · trust/an toàn/nhạy cảm → 4–5 / 3–4 / 4–5. Override qua hội thoại, không sửa file.

## 2. ANTI-DEFAULT (danh sách "AI-tell" của VIDEO — cấm rơi vào mặc định)
- Mọi shot **căn giữa / cùng một layout** → dùng `SHOT_VARIANCE`.
- **MỘT transition lặp toàn bộ** (crossfade everywhere) → transition đã được author tự động qua selector + engine (P1 DONE, wired trong `editor.finalize`).
- Footage **stock generic** không khớp ingredient/sản phẩm; hook-clip trùng result-clip.
- **"Phèn"**: quá nhiều particle/glow, gold chóe, oversaturate → tiết chế, vignette sâu, champagne-gold.
- **Superlative rỗng**: tốt nhất / số 1 / hoàn hảo / thần kỳ / duy nhất.
- **Script lạ** trong text (Hàn 촉 / Nhật / Trung / Cyrillic) — **chỉ tiếng Việt sạch**, HOA đủ dấu (Be Vietnam Pro).
- **Thời lượng shot đồng đều** = máy móc → vary durations (staggered, [[ref-video-technique]]).
- Caption **>12 từ** / tương phản thấp / **em-dash `—` lạm dụng** / fragment cụt ("ml …").
- Fake stats, logo-wall giả, version-footer, status-dot vô nghĩa.
- **Chai/sản phẩm lặp >60% số shot** → thay bằng badge/icon/ingredient.
- **Clone template cross-product** — mỗi listing một tông riêng, không đúc khuôn.

## 3. FLOOR CỨNG (không thương lượng)
- **≥30s** ([[video-min-duration]]); arc **opening→benefit→proof→trust→cta**; CTA **lắng** (fade_black).
- **Compliance VN fail-closed** (không trị/đặc trị/điều trị/100%/vĩnh viễn/tái tạo) — grounded `compliance.py`.
- Text tiếng Việt **CÓ DẤU**. Headline dùng **outline bằng text-shadow (KHÔNG stroke)**; glyph HOA: Montserrat rớt Ẫ/Ề/Ằ, Be Vietnam Pro CŨNG rớt Ẫ→Ã, Ỉ→Í → **NÉ các glyph này trong copy** (QA tự bắt qua `taste_critic._FRAGILE_GLYPHS` trước render).

## 4. KHI NÀO GỌI SKILL NÀY
Trước khi: (a) Bộ não soạn/ sửa **VideoPlan**; (b) **editor critic** chấm; (c) **taste-critic gate** (#2) chấm render. Nó là **rubric semantic** — tầng LLM của critic; tầng floor tất định kiểm các mục "cứng" ở trên.

Nguồn gu: `external_repos/taste-skill` (frontend, cho web UI pixelle) + [[video-craft-fixes]] + `docs/superpowers/specs/taste-guardrail.md`. Liên quan: [[match-listing-visual-identity]], [[editor-agent-quality-bar]].
