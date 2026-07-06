# Phase D — Product Authoring Layer Design

Status: DRAFT for user review (2026-07-06). Implementation plan comes after approval.

## Purpose

Turn `concept.json + category_profile + product registry + asset manifest` into a renderable
`native_data` (NativeReel beats) for ANY product — derived from that product's own context, never
cloned from Aloe/Serum/LALA. This is the last large piece between "blocked report" and a real MP4.

## The One Big Reuse Decision

The repo ALREADY has an LLM author: `pixelle/pixelle_video/pipelines/brief_to_native.py`
(BEAT_SPEC + Claude author + `normalize_native_data` + compliance re-lint). It authored the real
Aloe video. Phase D must EXTEND it — grounding its prompt in concept/profile — not build a second
author. Same reconciliation rule that governed the orchestrator (no parallel router/capsule).

Also reused as-is: `editor.finalize` (render+gates), VieNeu gen pattern, `services/audio_qa.py` +
`vo_timeline.py` (adaptive-export Phase 1), taste/compliance/QA floors, eval-store seeding.

## Pipeline

```
concept.json + category_profile + registry + manifest
  -> D2 assemble ProductBrief          (deterministic, zero-token)
  -> D3 LLM author -> native_data      (--allow-llm gated, budget-capped, CACHED)
  -> output gates                       (compliance by domain, taste floor, glyph, anti-clone)
  -> D4 VO: VieNeu gen + duration fit  (local, zero-token-API)
  -> D5 render via editor.finalize     (existing guarded branch, retry<=2)
  -> artifacts + eval seed              (existing)
```

## Binding Rules

### 1. Token policy and caching
Authoring is semantic -> it REQUIRES `--allow-llm` (with a per-run USD budget cap). The authored
`native_data` is written to the run dir AND registered in `products.index.json.brain_data` so
every later run is zero-token (render from cache). Re-author only with explicit `--reauthor`.

### 2. Prompt grounding (anti-clone at the source)
The author prompt receives ONLY: BEAT_SPEC (engine contract), the product's concept artifact,
category_profile (claim posture, concept requirements, BGM registry, voice persona), listing
context + visual identity, asset manifest (real asset ids only). It must NOT receive prior
products' data as style examples. Prior projects appear only as negative lessons already encoded
in BEAT_SPEC/taste rules.

### 3. Output gates (anti-clone at the output)
Beyond existing floors (compliance domain-aware, taste floor, fragile glyph, QA render rules):
- theme/palette must derive from `listing_visual_identity` (declared provenance field).
- `bgm` must be an id from the profile's `bgm_registry` (see rule 5).
- cross-product duplicate check: authored captions/headlines compared against other products'
  registered brain_data; > threshold identical long captions -> `CLONE_SUSPECT` finding, blocked.
- beats need not be the 7-beat arc; the author emits `beats_rationale` tied to the concept.
Optional (cheap, recommended): author 2 candidates in one call family; deterministic scorer
(`services/script_candidates.py` from adaptive-export Phase 2) + taste floor pick the winner.

### 4. VO loop (chicken-and-egg resolved deterministically)
Author writes VO lines per beat -> VieNeu generates wavs (voice from profile `voice_persona`
mapping; voice name MUST be verified against the installed VieNeu voice list — the manifest's
"Ngọc Lan" is unverified) -> measured durations (ffprobe) -> deterministic duration fit extends
beat `dur` (existing `vo_overrun` finding + auto_patch min_dur). Silence gaps checked by
`audio_qa` floors. Total stays >= 30s.

### 5. BGM registry becomes real
New `pixelle/data/bgm.index.json`: bgm id -> {file in public/, mood, categories}. Profiles already
name ids; this file maps them to actual audio. Validator: id referenced by a profile must exist in
the index; file existence follows the machine_local warn pattern. Initial content may map ids to
the existing bed as placeholder, with acquisition of per-category tracks tracked as a gap — but
the AUTHOR must still choose by id, so swapping real tracks later needs zero authoring changes.

### 6. Human gates preserved
Unknown compliance domain -> fail closed (already). baby_toys keeps `safety_claim_verification`.
Semantic compliance judge runs only under `--allow-llm`; without it the run may still render IF
the floor passes AND the profile does not require semantic review; otherwise gate
`SEMANTIC_REVIEW_PENDING`. Paid i2v stays approved-only (separate workstream).

### 7. ADAS is the future author (the self-evolve hook)
The author function is INJECTABLE: default = the extended brief_to_native author. An ADAS-evolved
video_plan author, once human-promoted, can slot in via `plan_to_native` (already built). Every
authored run seeds eval-store; `rate-run` scores close the loop. No auto-promotion.

## Sub-phases

- D2 assemble: deterministic ProductBrief builder + tests (zero-token). Registry gains
  `brain_data` write-back contract.
- D3 author: prompt grounding + output gates + caching + `--reauthor`. Tests with FAKE llm
  (0 tokens) proving grounding fields reach the prompt and gates catch violations (incl. a
  synthetic clone -> CLONE_SUSPECT).
- D4 VO: VieNeu voice-verify + gen + duration fit + audio floors (tests mock the wav durations).
- D5 E2E: snail_serum with `--allow-llm` once footage gate cleared (real or approved paid i2v);
  first proving run may end blocked at footage — that is still a success state.

## Definition of Done

```
python -m pixelle_video.orchestrator.run_product_video --product snail_serum \
    --out <mp4> --allow-llm
```
- authors native_data (or loads cached), generates VO, renders when gates allow;
- run dir holds native_data.json + vo manifest + all existing artifacts;
- zero-token re-run renders from cache;
- all gates (compliance domain, taste, glyph, QA, clone-check) evidenced in report.json;
- full suite + verify.ps1 green; works from repo root and pixelle/ (F1); utf-8 safe (B1).

## Risks

- Author drifts toward the old 7-beat template -> mitigations: concept-tied `beats_rationale`,
  CLONE_SUSPECT cross-product check, taste variety floors, candidate scoring.
- LLM cost creep -> budget cap + caching + reauthor-only-on-request.
- VieNeu voice mismatch -> hard verify voice name before gen; unknown voice = human gate.
- BGM stays one bed in practice -> the id indirection forces per-category swap to be data-only;
  acquisition listed as explicit gap, not silently "done".
