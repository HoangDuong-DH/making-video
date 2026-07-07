# CLAUDE.md — KOC-Video-Studio

Video KOC Shopee VN (mỹ phẩm Nga/EU). Đọc **`START_HERE.md`** trước để nắm cấu trúc/pipeline/cách chạy.
Cấu trúc: `pixelle/` (brain + agents + services) · `openmontage/` (NativeReel engine + vieneu + skills) · `external_repos/` (skill/repo tham chiếu) · `docs/superpowers/` (specs + plans).

## STANDING STANDARDS — bắt buộc tuân thủ mọi lúc
1. **NO HARDCODE** (rules / lists / design layout-position-transition). Dùng **2-layer**: primitive/floor tất định + judge/composer semantic grounded trong skills. → [`no-hardcode-adaptive-mindset`] · `docs/superpowers/specs/2026-07-01-adaptive-design-architecture.md`.
2. **TASTE GUARDRAIL (anti-AI-slop)** — trước khi soạn/critique VIDEO **BẮT BUỘC gọi skill `video-taste`** (`.claude/skills/video-taste`): Listing Read → 3 dial (SHOT_VARIANCE/MOTION_ENERGY/VISUAL_DENSITY) → anti-default video "AI-tell" → floor cứng (≥30s, compliance, tiếng Việt sạch). Là rubric semantic cho taste-critic (#2). Nền: `docs/superpowers/specs/taste-guardrail.md` + repo `external_repos/taste-skill` (13 skill frontend, đã cài `.claude/skills`, pinned — dùng cho **web UI pixelle**; video dùng `video-taste`). Map nhanh dir→tên invoke: `taste-skill`=`design-taste-frontend` (mặc định cho web UI) · `taste-skill-v1`=`design-taste-frontend-v1` (bản cũ) · `gpt-tasteskill`=`gpt-taste`; VIDEO dùng `video-taste`.
3. **SUPERPOWERS = HÀNH LANG BẮT BUỘC** (14 skill đã cài ở **`.claude/skills/`**, nguồn `external_repos/superpowers`). **Mọi việc hệ thống / kỹ thuật / hạ tầng / fix / refactor → PHẢI gọi skill superpowers liên quan TRƯỚC khi hành động** (≥1% khả năng áp dụng là bắt buộc invoke — theo `using-superpowers`). Bản đồ nhanh: bug khó → `systematic-debugging` · viết code → `test-driven-development` (test đỏ trước) · việc lớn → `brainstorming`→`writing-plans`→`executing-plans` · trước khi báo xong → `verification-before-completion` (bằng CHỨNG, không "should/probably") · review → `requesting-code-review`/`receiving-code-review` · song song → `dispatching-parallel-agents`/`subagent-driven-development` · đóng nhánh → `finishing-a-development-branch`. Cổng "done" = `verify.ps1` XANH; KHÔNG claim xong khi chưa verify. *(Kích hoạt đầy đủ hooks auto-dispatch: `/plugin marketplace add external_repos/superpowers` → `/plugin install superpowers` trong terminal Claude Code.)*
4. **COMPLIANCE VN** (fail-closed): `pixelle/pixelle_video/services/compliance.py` = thin floor + semantic judge; grounded `NĐ 342/2025 + TT06/ASEAN` (`docs/superpowers/specs/2026-07-01-compliance-rubric.md`). Luật đổi liên tục — chấm theo NHÓM, đừng hardcode danh sách.
5. **Canonical craft skill** = `openmontage/skills/creative/commercial-video.md` — đọc trước khi làm video; **evolve bằng cách APPEND, đừng fork**.
6. **Match listing**: mỗi video theo tông bộ ảnh CỦA listing đó; không clone template, không hardcode design cross-product.
7. **SESSION MINDSET** — đọc **`docs/SESSION_MINDSET.md`** đầu mỗi session: vai trò reviewer độc lập ("không tin báo cáo suông"), verify sâu (file tồn tại ≠ render-ready), human gates thiêng (listing/paid/token = user quyết), pattern F1/B1/F2/normalize-then-gate, tone tiếng Việt evidence-first.

## Run / verify
- Setup 1 lần: `powershell -File setup.ps1` + `setx ANTHROPIC_API_KEY "sk-ant-..."`.
- Test: `pixelle\.venv\Scripts\python -m pytest pixelle\tests -q` (số test tăng dần — chạy `verify.ps1`/pytest để xem con số hiện tại, đừng tin số ghi cứng trong docs).
- Gate: `powershell -File verify.ps1` (pytest + qa self-test + smoke render).
- Render Aloe: `cd pixelle ; .\.venv\Scripts\python run_editor.py --no-vision` (0 token; thêm `--data <file.json>` cho sản phẩm khác). Authoring từ brief: `run_aloe_brain.py --from-json`.
- Nhánh canonical: **`phase1-test-net`** (master chỉ là baseline cũ).

## Harness
Được phép fan-out subagent (Explore/general-purpose) cho research/review/parallel-build; subagent KHÔNG tự nest subagent. Ground bằng cách ĐỌC skill/repo thật, đừng đoán.
