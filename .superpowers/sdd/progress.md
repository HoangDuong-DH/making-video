# Superpowers SDD — progress ledger
Branch: phase1-test-net
Design: docs/superpowers/specs/2026-07-01-discipline-and-mas-design.md
Plan:   docs/superpowers/plans/2026-07-01-phase1-test-net.md

Phase 1 — test-net (DONE, 64 tests green):
- [x] Task 0  scaffold + venv baseline
- [x] Task 1-6  test files (paths/compliance/normalize/editor_edits/auto_patch/qa) via parallel subagents
- [x] Task 7  verify.ps1 gate
- [~] Task 8  red-green proof (qa + compliance floor proven) ; subagent review PENDING

Phase 1.5 — compliance redesign (per user: NO hardcoded deny-list):
- [x] Research VN law grounding (342/2025 + TT06/ASEAN + cases) -> docs/.../2026-07-01-compliance-rubric.md
- [x] compliance.py = thin FLOOR + SEMANTIC judge(check) ; tests rewritten (64 green)
- [x] wire check() LIVE into editor.finalize (floor+semantic judge) — reviewer must-fix #1
- [x] reviewer+red-team subagent DONE; acted on findings (floor false-positive fixed, observability, live RUBRIC test PASSED)
- [ ] finish-branch

Phase 2 (adaptive-design) — approved, building P1->P4 continuously:
- [x] P1a transitions.py SELECTOR (content-adaptive; kills OV=12 at decision layer) + tests (10) — 78 green total
- [ ] P1b engine: NativeReel.tsx renders each transition TYPE (cut/dissolve/fade_black/wipe/slide/zoom) + wire plan_transitions into render data + render-verify on Aloe
- [ ] P2 style-preset + design-RUBRIC + art-director composer (LLM authors design DATA)
- [ ] P3 tension/pacing curve + music-sync
- [ ] P4 layout system + seeded variation + design-lint in QA

Phase B - E2E orchestrator dry-run runtime:
- [x] Runtime orchestrator dry-run (ContextCapsule reuse, run artifacts, human gates, ADAS seed, verify integration) - commit pending; verify.ps1 GREEN (323 passed, 1 skipped).
Product Authoring D0-D1:
- [x] Task 1 complete (commit 4bb2bbe, focused 17 passed, verify.ps1 GREEN, review approved)
- [x] Task 2 complete (commit d90dec8, focused 10 passed, verify.ps1 GREEN, review approved)
- [x] Task 3 complete (commit 8ff881f, focused 23 passed, verify.ps1 GREEN, final review approved)
- [x] Task 4 complete (focused 36 passed, INDEX VALIDATION OK, verify.ps1 GREEN: 351 passed, 1 skipped)
- [x] Final review fixes complete (router/profile-domain + ADAS domain-neutral prompt + malformed-profile fail-closed; focused 40 passed, ADAS nearby 31 passed, verify.ps1 GREEN: 358 passed, 1 skipped)
