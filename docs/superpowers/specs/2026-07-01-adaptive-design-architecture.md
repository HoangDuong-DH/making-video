# Design — Adaptive (non-hardcoded) video-design architecture

> **Status (2026-07-02):** **P1 DONE** = transition selector (734c586) + engine per-beat (86b21e8) + **wiring vào `editor.finalize`** (2026-07-02) — mọi video brain-authored giờ có transition đa dạng tự động. **P2 (art-director composer) · P3 (tension/music-sync) · P4 (layout-system + design-lint): OPEN.** (Nhãn "P1a/P1b" trong ghi chú cũ = alias của P1.)

> Same 2-layer pattern that fixed compliance, applied to video DESIGN. Grounded in the design-skills inventory
> + the VibeFrame teardown (both in this session's research). Goal: kill "máy móc"/templated output — design
> decisions become AGENT-COMPOSED per content, not hardcoded pos/size/one-crossfade per beat.

## The honest tension (why we don't "remove all structure")
Remotion renders exact pixels — an LLM can't decide every pixel at render time (non-deterministic, un-cacheable,
un-verifiable). So, exactly like compliance's floor+judge:
- **PRIMITIVE layer (deterministic, engine):** a rich *parameterized design vocabulary* + hard safe-zone/contrast
  constraints. The engine renders a design-DATA spec exactly. Verifiable, cacheable, testable.
- **COMPOSE layer (semantic, an art-director agent):** authors the design DATA *adaptively* per product / content
  / music / mood, grounded in a DESIGN RUBRIC + style presets + selection tables. Emits DATA; never touches pixels.

## Design DATA shape (VibeFrame's key idea: prose-intent + typed cues)
Per beat, the agent emits **intent (prose)** + a **typed design cue dict** — NOT final coordinates:
```
{ intent: "reveal the hero; calm confidence; let it breathe",
  role: "hero|pain|proof|value|trust|cta",
  energy: "calm|medium|high", transitionIn: <chosen>, layout: <family>,
  motion: <easing/intent>, grade: <mood>, dur: <from VO + pacing>, ... }
```
A **composer** (agent or deterministic template fallback) translates intent+cues → concrete layout via a
LAYOUT SYSTEM (flex/grid + safe margins), never literal `top:Npx`. ("Layout-before-animation" — VibeFrame.)

## PRIMITIVE vocabulary to add to NativeReel (deterministic, the 9 gaps)
1. **Transition LIBRARY** (cut / dissolve / fade-black / wipe / slide / whip / zoom / match-cut), chosen PER junction — replaces the single hardcoded `OV=12` crossfade.
2. **Motion/easing presets** (easeOutCubic/InCubic/OutBack/OutElastic…) selected by motion INTENT — replaces one reused spring config.
3. **Layout SYSTEM** (flex/grid families + universal safe-zone 900×1400 + contrast checks) — replaces per-beat literal pos/size.
4. **Layer/material primitives** (grounding/contact-shadow/reflection, glass/frost material, vignette, particles, scrim) — already partly present, parameterize.
5. **Tension/pacing curve** (vary shot length, "never 3× same", Peak-End) driving beat `dur`.
6. **Music-sync** (audio-energy offset + beat-aligned cut points).
7. **Named STYLE PRESETS** table (palette + typography + composition + motion + transition + `avoid[]`) — agent picks/blends, not hardcodes.
8. **Motion/typography GUARDRAILS** (banned "AI-tell" defaults: no power2.out-on-everything, no single-duration, hierarchy Δ≥50%, locale line-height) — injected into the agent's system prompt.
9. **Seeded variation** (VARIANCE/MOTION/DENSITY dials) so two products never converge.

## Agent-decided DATA vs deterministic PRIMITIVE (from the design-skills mapping)
- **AGENT decides (DATA):** transition type+duration per junction · easing per animation · beat-duration sequence (tension curve) · layout family per beat (+ variety cap) · color grade profile+intensity by mood · overlay density by form-length · camera-move/zoom by pace · music offset.
- **ENGINE fixes (PRIMITIVE):** the fade/spring MATH, safe-zone/contrast geometry, subtitle-last + audio-boundary-fade mechanics, grounding/material RENDER technique, codec/export, duration arithmetic, the design-cue SCHEMA the agent fills.

## Contract & QA (VibeFrame's nextActions/fixOwner)
`qa.py` emits classified issues `{code, severity, fixOwner: auto|agent, safeToAutoRun}`; deterministic ones auto-patch (existing), agent-judgment ones go to the art-director. Add lintable design RULES (every junction has a transition; no exit-anim except last scene; layout-family variety; hero never overlaps) + the full-res critic. Score = 100 − 25·err − 8·warn − 2·info.

## Phasing (each phase = its own superpowers cycle: plan → TDD → verify → review)
- **P1 — Transition library + per-junction selection** (biggest visible win; replaces OV=12). Data: `transitionIn/Out` per beat; engine renders each type; agent picks by energy×mood×position table.
- **P2 — Style-preset + design-RUBRIC + art-director composer** (the "no hardcode" core): agent authors design DATA from presets + guardrails; keep a deterministic template fallback (cheap tier).
- **P3 — Tension/pacing curve + music-sync** (beat durations + cut points from content/audio).
- **P4 — Layout system + seeded variation + design-lint in QA**.

## NOT adopting (from VibeFrame teardown)
External paid-provider routing / per-asset USD budgets / async job polling (we render locally free-tier); Hyperframes HTML/GSAP primitives (we're Remotion — adopt the *vocabulary*, not the impl); VibeFrame's built-in agent loop (our Claude brain is the outer loop).

## GATE
Approve → I plan P1 (writing-plans, TDD) first (transition library — most visible, self-contained), build it through the full superpowers cycle, verify on the Aloe video, then P2→P4. Nothing coded before approval.
