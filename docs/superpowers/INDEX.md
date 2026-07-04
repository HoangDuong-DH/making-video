# INDEX — docs/superpowers (specs + plans)

> Cập nhật 2026-07-02. Mỗi doc 1 dòng: tên · mục đích · trạng thái THẬT (đừng tin status ghi trong thân doc cũ nếu mâu thuẫn với đây — mỗi file cũng đã có dòng `Status (2026-07-02)` ở đầu).

| File | Mục đích | Status |
|---|---|---|
| `specs/2026-07-04-e2e-orchestrator-foundation-design.md` | E2E orchestrator foundation: generated indexes, product/asset registry, persistent context, rule-based routing, bounded render loop, ADAS outcome seed | **SPEC REVIEW FIXES APPLIED**; Phase A0/A plan written |
| `specs/2026-07-04-product-authoring-guardrails-amendment.md` | Binding amendment before Phase D: category profiles, compliance domains, concept-before-beats gate, paid asset gate, human input CLI, BGM registry, backup | **AMENDMENT WRITTEN**; D0/D1 must precede Product Authoring Layer |
| `plans/2026-07-04-e2e-orchestrator-phase-a.md` | Phase A0/A implementation plan: reconcile WIP, generate project index, add product registry, add asset manifest, wire cheap validator into `verify.ps1` | **PLAN WRITTEN**; ready for subagent-driven implementation |
| `plans/2026-07-04-e2e-orchestrator-phase-b.md` | Phase B implementation plan: runtime dry-run orchestrator, run artifacts, human gates, ADAS eval-store seed, cheap verify integration | **PLAN WRITTEN**; ready for implementation |
| `plans/2026-07-04-product-authoring-d0-d1-plan.md` | Implementation plan for D0/D1: category profile registry, compliance-domain plumbing, concept/angle artifact before beat authoring | **PLAN WRITTEN**; execute before Phase D |
| `specs/2026-07-04-adaptive-multi-agent-video-export-design.md` | Adaptive export contracts/planner: ContextCapsule, router, script scoring, visual beat planning, patch action report | **PLANNER DONE**; runtime orchestration moved to `2026-07-04-e2e-orchestrator-foundation-design.md` |
| `specs/2026-07-01-adaptive-design-architecture.md` | Kiến trúc design 2-layer (primitive tất định + composer semantic); phasing P1–P4 | **P1 DONE** (transition selector + engine + wiring vào `editor.finalize`); P2–P4 **OPEN** |
| `specs/2026-07-01-adas-integration-proposal.md` | Proposal đưa ADAS vào làm offline optimizer an toàn (sandbox + evaluator + human gate) | **P0 COPY DONE** (ef1247a); đã mở rộng video_plan + evolve/promotion human-gated |
| `specs/2026-07-01-adas-datadict-domain.md` | ADAS domain #2: agent author VideoPlan (data dict), evaluator render-free | **DONE** (ace2059, ab32b74; evaluator có sàn ≥30s + đối chiếu brief target) |
| `specs/2026-07-01-system-evolution-roadmap.md` | Roadmap tiến hoá: #2 taste-critic · #3 ADAS self-evolve · #4 TTS finetune | #2 **BUILT** (floor wired, vision judge opt-in) · #3 **BUILT** (eval_store + CLI `--from-store`) · #4 **scaffold BUILT** (chưa train thật) |
| `specs/taste-guardrail.md` | Chuẩn anti-AI-slop (tell-list, dials, banded scoring, điểm áp) | **LIVE** ở critic + transitions (P1); prevention tại author/render = P2/P4 **OPEN** |
| `specs/2026-07-01-compliance-rubric.md` | Grounding pháp lý QC mỹ phẩm VN (NĐ 342/2025, TT06/ASEAN) cho `compliance.py` | **DONE** — LIVE trong compliance judge |
| `specs/2026-07-01-discipline-and-mas-design.md` | Design kỷ luật superpowers (test-net) + hướng MAS harness | Phase 1 (test-net) **DONE**; MAS harness **OPEN** |
| `plans/2026-07-01-phase1-test-net.md` | Plan chi tiết Phase 1: pytest regression net + `verify.ps1` gate | **DONE** — suite chạy qua `verify.ps1` (nhánh canonical `phase1-test-net`) |

## Enhancement kế tiếp (chưa làm)
- Karaoke word-sync cho NativeReel.
- Per-scene color grade + film grain.
- BGM beat-sync thật (cut theo beat nhạc).
- ADAS P2 art-director composer.
