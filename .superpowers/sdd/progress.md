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
- [ ] wire check() into brief_to_native (semantic pass at authoring)
- [ ] reviewer + red-team subagent (adversarial: slip a claim past)
- [ ] finish-branch
