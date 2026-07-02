# System-evolution roadmap — taste-critic · ADAS self-evolve · TTS finetune  (plan-first)

> **Status (2026-07-02):** #2 taste-critic ĐÃ BUILD + wire FLOOR vào `editor.finalize` (119760e, ac6ab49 — vision judge là opt-in, KHÔNG auto). #3 ADAS ĐÃ BUILD: eval_store (281f12f) + evolve/promotion human-gated (be87647) + CLI `run_adas --domain video_plan --from-store <path> [--min-rating N]`; sau khi ship gọi `eval_store.record_outcome(...)`. #4 tts_finetune = scaffold BUILT (8e5b276, KHÔNG train thật, human-gated).

> Written via the `writing-plans` hallway. #1 (superpowers as live skills) is DONE. Below are #2 (build now),
> #3 + #4 (plan-first, risky → no code until approved). All obey the standing standards: 2-layer, no-hardcode,
> compliance fail-closed, human-gated, taste guardrail.

## #2 — TASTE-CRITIC GATE for every video  (BUILD, TDD)
**Goal:** no render is "done" until it passes a taste critic — applies taste-skill's judgment directly to each video, anti-AI-slop.

**2-layer (no hardcode):**
- **PRIMITIVE / floor (deterministic, cheap, testable):** ffmpeg-extract N key frames (1 per beat) → checks grounded in `taste-guardrail.md` + [[clip-quality-bar-and-baked-text]] (xem `docs/memory-glossary.md`): caption contrast/legibility, safe-zone, **foreign-script reuse** (from NativeReel fix), duplicate-layout across beats, palette-outlier beat, on-screen density (element/word count ceiling), duration ≥30s ([[video-min-duration]]). Emits structured issues; some hard (block), most soft.
- **JUDGE (LLM vision):** send the key frames to Claude vision with a taste RUBRIC distilled from `taste-skill` (gu / không "máy móc" / tương phản / nhịp / real-vs-AI-slop footage / on-brand). Returns `{score 0..1, slop_flags[], issues[]}` per frame + overall. try/except → degrade to floor (like compliance judge).
- **Gate:** overall < threshold OR any hard floor issue → route to editor `auto_patch` (or surface to human). Log every verdict.

**Files:** `pixelle/pixelle_video/services/taste_critic.py` (floor + `review_taste(frames, judge)`). Thực tế đã build: **FLOOR wired vào `editor.finalize`** sau render (mirror wiring của compliance); **vision judge là OPT-IN**, không tự chạy. **TDD:** floor fully unit-tested; judge mocked with a fake vision-LLM (0 tokens) proving the gate + degrade path; one live smoke on the Aloe frames.
**Grounded in:** taste-skill principles · taste-guardrail · vibeframe (pacing/edit vocab). **Not hardcoded:** thresholds are documented heuristics; the judge is the semantic layer.

## #3 — ADAS "self-evolve after each project" — SAFE version  (PLAN-FIRST)
**Reality today:** ADAS is offline, on TOY data, human-gated, run on demand — NOT auto after each project. To approach the user's vision safely:
1. **Outcome capture:** after each shipped project, append `{brief, final plan, captions, human edits, (later) performance signal}` to `adas_runs/eval_set/` → this REAL eval-set gradually replaces the toy set (the "learn from each project" part).
2. **Evolve trigger:** an **opt-in** `run_adas --domain video_plan --eval-set real` (NOT auto-fired after each project at first — safer) that runs the search on accumulated real evals.
3. **Human-gated promotion:** winner agent proposed → human reviews report → if approved, its prompt/code is promoted into the authoring layer as a **reviewed config change** (still: no model-code runs outside the sandbox, no auto-deploy, no production runtime edit without review).
**Explicitly NOT:** autonomous production self-modification. "Self-evolve" = accumulate real evals + periodic human-gated evolution. Deliverable: this plan → build (TDD) after approval.

## #4 — TTS periodic finetune (VieNeu) — SAFE version  (PLAN-FIRST)
**Reality:** daily-auto finetune is unsafe — no eval gate → drift/voice degradation. Safe pipeline:
1. **Collect** approved VO clips from projects (consented voice data) → dataset store.
2. **Periodic finetune** (on-demand / weekly, NOT daily-auto) producing a NEW checkpoint (versioned, never overwrites current).
3. **EVAL GATE before promote:** A/B listen samples + objective metrics (ASR-WER on held-out lines, speaker-similarity, a MOS-proxy). Promote ONLY if better than current **and** a human approves; else keep current (rollback = default).
**Explicitly NOT:** unattended daily promotion; "hoàn hảo mỗi ngày" is replaced by "measurably better per reviewed cycle." Deliverable: this plan → build after approval.

## Video-editing repos (cross-cutting)
- `vibeframe` → edit/pacing vocabulary, already feeding transition engine (P1 = selector + engine + wiring, DONE) + will feed the taste-critic rubric (#2).
- `moviepy` → candidate real TOOL (trim/concat/15s-cut export) — wire when needed.
- `NarratoAI` / `video-use` → narration/agent references — evaluate per need, not auto-wired.

## Order
#1 DONE → **#2 build (TDD)** → #3 build after plan approval → #4 build after plan approval.
