# Design - Adaptive Multi-Agent Video Export Pipeline

Status: implemented as a planner/report layer through Phase 1-5 on 2026-07-04.
runtime orchestration is intentionally not implemented here. The runtime E2E
orchestrator is specified in
`2026-07-04-e2e-orchestrator-foundation-design.md` and must build on the
contracts in this document instead of creating parallel context/router formats.

## Purpose

Build a context-aware multi-agent pipeline for exporting KOC/product videos with
voiceover, audio mix, QA, and render output. The pipeline must reduce manual
repair loops like the recent toy-video case: voiceover drifted behind visuals,
some segments were silent, loudness varied, and TTS misread product terms.

The main design rule is the repository standard: no hardcoded creative behavior.
Hardcode only deterministic floors and primitives. Let semantic agents read the
context, generate options, and let judges/QA select or reject candidates.

## Non-Goals

- Do not replace the existing Pixelle/OpenMontage render stack.
- Do not build a generic autonomous agent framework.
- Do not let agents write pixels, edit arbitrary files, or bypass QA.
- Do not hardcode one global script style, one transition style, or fixed agent
  ordering for every video.

## Core Idea

The system has two layers.

Primitive layer:
- deterministic code, schemas, ffmpeg operations, silence/loudness checks,
  sample-rate checks, duration arithmetic, and file exports.
- safe to test and repeat.

Semantic layer:
- agents that understand the video/listing/context and emit structured data.
- agents choose candidates, explain decisions, and expose confidence/risks.
- judges select the best candidate using rubric plus deterministic QA evidence.

The semantic layer never directly mutates the final media. It emits data. The
primitive layer renders and verifies that data.

## Pipeline

```text
Input
-> ContextReader
-> TaskRouter
-> AgentPlan
-> CandidateGeneration
-> SemanticJudge
-> DeterministicQA
-> RenderOrPatch
-> Verify
-> Report
```

## Context Capsule

Every run starts by creating a context capsule. This is the single source of
truth that all agents receive.

Required fields:
- `source_video`: path, duration, fps, resolution, audio metadata.
- `task_intent`: example values: voiceover_existing_video, product_video_from_listing,
  render_fix, taste_review.
- `product_context`: product type, audience, listing text or inferred product
  context, known claims, known pronunciation replacements.
- `visual_beats`: time ranges and scene summaries.
- `audio_constraints`: target loudness, max peak, allowed silence, sample rate.
- `quality_bar`: taste rubric, compliance rubric, and user preferences.
- `assets`: images, audio, prior outputs, generated frames, contact sheets.

The capsule is data, not prose only. Agents can add fields, but each field must
have provenance: confirmed, inferred, or generated.

## Agent Roles

### ContextReader

Reads files and existing artifacts. It does not decide creative output. It
produces the context capsule and lists missing inputs.

### VideoBeatAgent

Detects visual beats from a video. It can use sampled frames, contact sheets,
OCR, and scene-change detection. Output is a list of semantic beats:

```json
{
  "start_ms": 44200,
  "end_ms": 49700,
  "scene": "fabric visual card spread with 9 images per face",
  "onscreen_text": ["9 hinh/mat"],
  "confidence": 0.82
}
```

### TaskRouter

Chooses which agents are needed for the task. It must choose based on the
context capsule, not a fixed pipeline.

Examples:
- existing video plus voiceover request -> VideoBeatAgent, ScriptAgent,
  PronunciationAgent, AudioComposerAgent, AudioQAAgent, RenderAgent.
- listing to full video -> ListingReader, CreativeBriefAgent, VideoPlanAgent,
  ComplianceJudge, RenderAgent, QAAgent.
- failed output -> QAAgent, RootCauseAgent, PatchPlanner, RenderAgent.

### ScriptAgent

Generates multiple voiceover/script candidates from visual beats and product
context. It must preserve beat alignment: every line has a target beat, target
duration, and reason.

### PronunciationAgent

Normalizes text before TTS. It uses a data-driven dictionary plus semantic
fallback. It must avoid hardcoded product-specific strings in code.

Example dictionary data:

```json
{
  "LALA VISUAL": "the kich thich thi giac zig zag",
  "9 hinh/mat": "chin hinh tren mot mat",
  "0-3 thang": "khong den ba thang"
}
```

The dictionary lives in config/data, not inside the audio composer code.

### AudioComposerAgent

Places voiceover lines onto the timeline. It emits an audio plan:

```json
{
  "line_id": "vo_012",
  "text": "Moi mat co chin hinh...",
  "start_ms": 44400,
  "target_end_ms": 49300,
  "max_duration_ms": 4900,
  "tts_profile": "vieneu_truc_ly_cheerful",
  "tempo_policy": {"min": 0.92, "max": 1.24}
}
```

It does not render audio directly. Rendering is deterministic.

### SemanticJudge

Scores candidate plans before render:
- visual alignment
- natural Vietnamese
- no unwanted English reading
- density and pacing
- claim safety
- taste fit
- risk of TTS overflow

It chooses the candidate with the best expected outcome and records why.

### AudioQAAgent

Runs deterministic checks after TTS and after final mix:
- stream exists
- sample rate is 48000 Hz
- no clipping
- integrated loudness within target range
- no silence longer than configured threshold
- each VO segment duration fits its beat
- final audio duration matches video duration

It emits issues with owners:

```json
{
  "code": "VO_SILENCE_GAP",
  "severity": "error",
  "start_ms": 44440,
  "end_ms": 47400,
  "fix_owner": "AudioComposerAgent",
  "safe_to_auto_run": true
}
```

### RenderAgent

Executes the deterministic render/mux command from a validated plan. It cannot
invent script, timing, or claims.

### CriticAgent

Reviews the final output report. It may request another candidate or patch only
when QA evidence or rubric issues justify it.

## Option Selection

For creative decisions, generate at least two candidates when cost is cheap:
- concise and strongly synced
- natural KOC style
- sales-forward or CTA-forward when the product context supports it

The judge selects by score. The score combines semantic rubric and deterministic
QA penalties:

```text
score = semantic_score
      - 25 * error_count
      - 8 * warning_count
      - timing_penalty
      - pronunciation_penalty
```

Deterministic QA errors can block a candidate even if the semantic score is high.

## Data Contracts

Core files to introduce during implementation:
- `pixelle/pixelle_video/agents/router.py`
- `pixelle/pixelle_video/agents/contracts.py`
- `pixelle/pixelle_video/services/audio_qa.py`
- `pixelle/pixelle_video/services/vo_timeline.py`
- `pixelle/pixelle_video/services/pronunciation.py`
- `pixelle/pixelle_video/pipelines/adaptive_video_export.py`
- `pixelle/data/pronunciation/*.json`

These names are proposed boundaries, not final implementation details. The plan
phase should verify existing patterns first.

## Deterministic Floors

The following are allowed to be deterministic:
- output audio sample rate: 48000 Hz.
- no final audio gaps over configured threshold, default 700 ms.
- max true peak target: no higher than -1.0 dBTP.
- final audio duration must be within 100 ms of video duration.
- every VO line must have a target visual beat.
- every agent output must validate against schema.
- every final export must include an evidence report.

These are floors. They are not creative scripts or fixed layouts.

## Failure Handling

If QA fails:
1. Classify the issue.
2. Assign fix owner.
3. Auto-patch only deterministic issues.
4. Ask semantic agent for a new candidate only when the issue requires judgment.
5. Stop after repeated failures and report the root cause.

Example:
- Silence gap -> AudioComposerAgent adjusts timings or adds contextual filler.
- Pronunciation mismatch -> PronunciationAgent updates normalized text data.
- Loudness variation -> AudioQAAgent applies deterministic normalization.
- Unsafe claim -> ComplianceJudge requests rewrite.

## Testing Strategy

Unit tests:
- context capsule schema validation.
- pronunciation replacement from data file.
- VO line duration fitting.
- silence detection parser.
- loudness/peak parser.
- router chooses expected agent set from synthetic contexts.

Integration tests:
- toy-video fixture with known silence gap around 45 seconds.
- generated audio plan has no gap over threshold.
- final ffprobe confirms video/audio stream and 48000 Hz audio.
- final silencedetect has no gap over configured threshold.

Regression tests:
- terms like `LALA VISUAL` are normalized before TTS.
- a line longer than its target beat is rejected or tempo-adjusted within bounds.

## Success Criteria

- One command can export a voiceover video from a source video and script intent.
- The system produces a report explaining agent choices and QA evidence.
- No final export can pass with missing audio, wrong sample rate, clipping, or
  long silence gaps.
- VO timing is beat-aware rather than a single concatenated narration track.
- Pronunciation fixes live in data, not code.
- The pipeline can route different video tasks to different agent sets.

## Phased Implementation

Phase 1 - Audio QA and VO timeline foundation:
- contracts for context capsule, visual beats, VO lines, audio plan, QA issues.
- deterministic audio QA service.
- timeline-aware muxing from a structured audio plan.
- tests using the recent toy-video failure mode.

Phase 2 - Pronunciation and script candidates:
- data-driven pronunciation dictionaries.
- ScriptAgent output schema.
- candidate scoring before TTS.

Phase 3 - Router and multi-agent orchestration:
- TaskRouter chooses agent sets from context.
- issue ownership and patch loop.

Phase 4 - Visual beat extraction:
- frame sampling, contact sheet, OCR/scene summaries, and confidence metadata.

Phase 5 - Full adaptive export command:
- one command path for source video -> context -> agents -> render -> QA report.

## Open Risks

- OCR and visual scene summaries may be noisy. The first implementation should
  allow manual beat overrides.
- TTS can still vary between runs. The system must measure generated duration
  after TTS, not assume it.
- Semantic agents can overfit to a previous product. The context capsule and
  judge must force product-specific grounding.
- Too many agents can slow down simple exports. The router should support a
  cheap deterministic path when the task is simple.

## Approval Gate

After this spec is reviewed, implementation should start with Phase 1 only:
audio QA plus timeline-aware VO export. That phase directly addresses the most
expensive recent failures while keeping scope small and testable.
