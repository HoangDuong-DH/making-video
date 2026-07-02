# Taste guardrail — the anti-AI-slop STANDARD (hành lang tiêu chuẩn)

> Nguồn: `external_repos/taste-skill/skills/taste-skill/SKILL.md`. Đây là hành lang CHẤT LƯỢNG + ĐỘ TIẾT CHẾ
> ("về lượng") cho MỌI video — mục tiêu: tránh AI-slop tối đa. Áp ở 3 điểm:
> (1) **art-director composer (P2)** — inject nguyên khối này vào system prompt khi author design DATA;
> (2) **editor_critic.py** — chấm theo đây (đã bake band-điểm + tell-list);
> (3) **design-lint trong qa.py (P4)** — cưỡng chế các luật máy kiểm được.

## A. AI-SLOP TELLS — cấm / trừ điểm (mỗi dấu hiệu THẤY ĐƯỢC = −delta hoặc lint-fail)
- **Font "AI-tell" mặc định**: Inter / Roboto / Poppins / Syne / Montserrat-cho-mọi-thứ — trừ khi brief ép. Font phải chọn CÓ LÝ DO (pairing rule, hierarchy Δ ≥ 50%).
- **Motion vô hồn**: `power2.out`/1 spring-config cho MỌI thứ; >2 tween cùng easing trong 1 scene; MỌI thứ 0.4–0.5s. → cảnh chậm nhất phải **≥3× cảnh nhanh nhất**; **MOTION PHẢI CÓ ĐỘNG CƠ** (hierarchy / story / feedback / state-change) — linear easing bị cấm cho chuyển động.
- **Center-bias**: dồn hết ra giữa. → ép split-screen / left-align / asymmetric theo `DESIGN_VARIANCE`.
- **Lặp layout**: ≥4 khối cùng 1 layout-family = BAN (section-layout-repetition). Zigzag cap 2 liên tiếp.
- **Transition đơn điệu**: 1 kiểu cho mọi junction (đúng `OV=12` cũ) → phải varied theo content (đã có `transitions.py` selector, variety ≥3).
- **Vật liệu phèn**: shadow đen thuần (phải TINT theo nền); glass phẳng (cần 1px inner-border + inner-shadow); chip/badge 1 kiểu không vật liệu.
- **Hero sai**: sản phẩm mờ nhạt / trôi nổi không grounding / crop dư / bị che.
- **Z-index spam · khoảng trống chết mênh mông · nội dung dồn 1 góc · số/hero mờ như bóng ma.**

## B. DIALS — suy từ brief, KHÔNG cứng ("về lượng")
`DESIGN_VARIANCE` · `MOTION_INTENSITY` · `VISUAL_DENSITY` — map vibe brief (minimalist / premium / playful) → range.
**Density có TRẦN: tiết chế > nhồi. Nhiều ≠ đẹp** — đây là phần "lượng" của hành lang: giới hạn số phần tử/hiệu ứng đồng thời.

## C. BANDED SCORING (audit-first — đã trong editor_critic)
Khởi đầu 5. Liệt kê MỌI tell + delta TRƯỚC → `score = 5 + Σdelta`, kẹp [1,10]. Tuyệt đối không nói 8 khi đang liệt kê 4 lỗi.
`9-10` brand global · `7-8` tốt · `5-6` "rẻ tiền" nhiều chỗ · `3-4` máy móc · `1-2` hỏng.

## D. ENFORCEMENT — nơi áp (trạng thái)
| Điểm áp | Trạng thái |
|---|---|
| `editor_critic.py` CHECKLIST (chấm post-render theo A+C) | ✅ có |
| `transitions.py` — selector + engine + wiring vào `editor.finalize` (junction được author tự động) | ✅ P1 DONE |
| **P2 art-director composer** — inject A+B vào system prompt khi author DATA | ⏳ chưa |
| **P4 `qa.py` design-lint** — cưỡng chế: font-default, single-easing, layout-repetition, density-cap, hero-grounding | ⏳ chưa |

→ "Đã áp taste như hành lang chưa": **post-hoc (critic) + transition variety (P1 DONE: selector + engine + wiring) = RỒI; ngăn-ngừa tại author/render (P2/P4) = ĐANG xây.** Doc này là nguồn chung cho cả ba, để không mỗi nơi hiểu một kiểu.
