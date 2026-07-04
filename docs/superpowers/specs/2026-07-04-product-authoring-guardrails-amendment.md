# Product Authoring Guardrails Amendment

Status: accepted as required architecture adjustment on 2026-07-04.

This amendment extends the E2E orchestrator foundation before Phase D. It
exists because a renderable Product Authoring Layer can still fail if it
inherits hidden defaults from previous projects. The system must not hardcode a
cosmetics-only law model, a fixed seven-beat story template, shared music, or a
single asset acquisition path.

## Binding Rules

### D0 Comes Before Phase D

Phase D must not author product video beats until the product has a resolved
`category_profile`.

The profile is data, not code. It describes:
- product category and market
- compliance domain
- allowed claim posture
- required human gates
- BGM/music direction
- asset generation policy
- concept requirements

Initial profiles:
- `cosmetics_vn`
- `baby_toys`

The first implementation may keep compliance checks conservative for
`baby_toys`, but it must not silently reuse the cosmetics domain. Unknown or
unsupported profile ids fail closed with a human gate.

### Concept First, Beats Second

Product authoring must produce a concept/angle artifact before generating
NativeReel beats.

Required concept fields:
- `product_id`
- `category_profile_id`
- `listing_read`
- `core_tension`
- `angle_name`
- `angle_rationale`
- `visual_world`
- `proof_source`
- `anti_template_checks`
- `taste_gate`

The concept must be grounded in the product's own listing context, category
profile, and asset manifest. Prior projects may be used only as negative
lessons or reusable engine constraints, not as the target style standard.

The taste gate can be deterministic first. When `--allow-llm` is enabled, the
orchestrator may run a semantic/vision taste judge with a budget cap. The
default remains zero-token.

### Paid AI Footage Is A Gated Asset Path

Asset gap handling must distinguish:
- `missing_human_asset`
- `generatable_local`
- `generatable_paid`
- `present`

For paid i2v paths, the report must include provider, estimated cost, cache key,
draft/final tier, and `approved=True` requirement. No paid call may run without
human approval. A paid generated asset must be written back to the manifest or
run artifact with provenance.

### Human Input CLI Is Part Of The Loop

The orchestrator needs two human-input commands:
- `rate-run <run_id> <score>` appends a follow-up eval-store record that
  references the original `run_id`.
- `verify-listing <product_id>` records that the user verified product listing
  facts/claims for a product, clearing the listing verification gate without
  mutating historical run reports.

Both commands append evidence. Neither mutates old eval-store records.

### BGM Is Profile Driven

No product author may default every video to the same `bgm.mp3`. Category
profiles expose a BGM registry or music direction. Product authoring chooses
from that profile and writes the choice into the video data.

### Backup Is Required For Paid Assets And Learning Data

Generated paid footage, VO files, and `eval_store.jsonl` live in gitignored
areas by design. A backup script or documented backup checklist must exist
before the project depends on those assets for repeated production.

## Updated Phase Order

1. D0: category profiles and compliance-domain plumbing.
2. D1: concept/angle gate before beat authoring.
3. Phase D: Product Authoring Layer creates renderable `native_data`.
4. Human input CLI: rating and listing verification commands.
5. Paid AI footage gate: connect `generatable_paid` assets to approved i2v.
6. Semantic taste in `--allow-llm` branch and backup workflow.

Batch runners, publishing metadata, karaoke sync, BGM beat-sync, and ADAS
auto-promotion remain later work.

## Success Criteria

- Product authoring cannot run without a category profile.
- Compliance domain is selected from profile data, not a cosmetics default.
- Concept artifact exists and passes a taste gate before beats are generated.
- Asset gap reports can represent paid generatable footage without running it.
- Human listing verification and rating can be appended as evidence.
- BGM choice is derived from profile/listing context.
- Paid/generated local artifacts and eval-store data have a backup path.
