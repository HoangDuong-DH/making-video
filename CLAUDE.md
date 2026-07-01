# CLAUDE.md — KOC-Video-Studio

Video KOC Shopee VN (mỹ phẩm Nga/EU). Đọc **`START_HERE.md`** trước để nắm cấu trúc/pipeline/cách chạy.
Cấu trúc: `pixelle/` (brain + agents + services) · `openmontage/` (NativeReel engine + vieneu + skills) · `external_repos/` (skill/repo tham chiếu) · `docs/superpowers/` (specs + plans).

## STANDING STANDARDS — bắt buộc tuân thủ mọi lúc
1. **NO HARDCODE** (rules / lists / design layout-position-transition). Dùng **2-layer**: primitive/floor tất định + judge/composer semantic grounded trong skills. → [`no-hardcode-adaptive-mindset`] · `docs/superpowers/specs/2026-07-01-adaptive-design-architecture.md`.
2. **TASTE GUARDRAIL (anti-AI-slop)** — `docs/superpowers/specs/taste-guardrail.md`. Cấm font/motion/layout "AI-tell"; motion phải có động cơ; density có trần (tiết chế > nhồi). Áp ở critic + art-director (P2) + QA design-lint (P4).
3. **SUPERPOWERS method** (`external_repos/superpowers`): brainstorm → spec → plan → **TDD (test đỏ trước)** → **verify bằng BẰNG CHỨNG** (không "should/probably") → subagent-review → finish-branch. Cổng "done" = `verify.ps1` XANH. KHÔNG claim xong khi chưa chạy verify.
4. **COMPLIANCE VN** (fail-closed): `pixelle/pixelle_video/services/compliance.py` = thin floor + semantic judge; grounded `NĐ 342/2025 + TT06/ASEAN` (`docs/.../2026-07-01-compliance-rubric.md`). Luật đổi liên tục — chấm theo NHÓM, đừng hardcode danh sách.
5. **Canonical craft skill** = `openmontage/skills/creative/commercial-video.md` — đọc trước khi làm video; **evolve bằng cách APPEND, đừng fork**.
6. **Match listing**: mỗi video theo tông bộ ảnh CỦA listing đó; không clone template, không hardcode design cross-product.

## Run / verify
- Setup 1 lần: `powershell -File setup.ps1` + `setx ANTHROPIC_API_KEY "sk-ant-..."`.
- Test: `pixelle\.venv\Scripts\python -m pytest pixelle\tests -q` (hiện 78 pass).
- Gate: `powershell -File verify.ps1` (pytest + qa self-test + smoke render).
- Render Aloe: `cd pixelle ; .\.venv\Scripts\python run_editor.py --from-json`.

## Harness
Được phép fan-out subagent (Explore/general-purpose) cho research/review/parallel-build; subagent KHÔNG tự nest subagent. Ground bằng cách ĐỌC skill/repo thật, đừng đoán.
