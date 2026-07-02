# ADAS domain #2 — DATA-DICT (video-plan) authoring  ·  PROPOSAL (plan-first, no code until approved)

> **Status (2026-07-02):** ĐÃ BUILD (commit ace2059, ab32b74). Evaluator giờ có thêm **sàn thời lượng ≥30s** và đối chiếu `target_seconds` của brief. Chạy: `run_adas --domain video_plan`.

> Extends the ADAS offline optimizer (P0 = COPY, DONE, commit ef1247a) to a second, harder domain: agents that
> AUTHOR the video *plan* (the "brain" data dict) — shot list + captions + transitions + timing + structure —
> BEFORE it compiles to NativeReel props. Same safety envelope as P0. **Render-free** — the fitness is a PROXY,
> never a real render; the ultimate judge stays human + a real render OUTSIDE the loop.

## Why this domain (and why it's harder than COPY)
COPY optimized `{headline, body, cta}` — a flat, easy-to-grade output. DATA-DICT optimizes a *structured plan*:
narrative arc, pacing, transition choice, caption craft, asset grounding. This is exactly the "COMPOSE layer"
of [adaptive-design-architecture](2026-07-01-adaptive-design-architecture.md) — so a better plan-author agent
directly serves the real product. The catch: **design quality can't be fully graded without rendering**, and P0
forbids render in the loop. So the evaluator is an HONEST PROXY (structure/pacing/transition/caption/asset
heuristics grounded in the written specs), not a quality certificate. Search uses the proxy to *guide*; a human
+ real render *decide*. We will say this plainly in every report.

## Safety envelope (UNCHANGED from P0 — non-negotiable)
- New package `adas_domains/video_plan_authoring/` — **must NOT import `pixelle_video`**. Production reuse
  (compliance floor) only via the existing `python -I` **subprocess probe** boundary.
- Reuse P0 infra verbatim: `sandbox.py` (isolation + mediated LLM-RPC + timeout kill), `static_validation.py`
  (AST allowlist), `registry.py`, `bootstrap_ci`, `llm_client.py`.
- **NEVER render** inside the sandbox/loop. NO production runtime edits. NO auto-deploy. Meta-agent never touches
  secrets/auth/billing/payment/db/admin. Winner is reported, NOT deployed — human reviews.
- Candidate still `forward(self, taskInfo)` under the same allowlist (json/math/re/random/… only).

## Candidate contract
`taskInfo` = a ProductBrief-like dict: `{product, benefits:[...], tone, assets:[ids], target_seconds, cta_goal,
listing_identity?}`. Returns a **VideoPlan** dict (a faithful REDUCED subset of the design DATA shape — enough to
grade render-free, not the full Remotion prop tree):
```
VideoPlan { theme:str, target_seconds:float, shots:[Shot](>=3), cta:{text:str} }
Shot { role, intent, caption, seconds>0, transition_in, asset_ref, energy, motion }
  role         in {opening, benefit, ingredient, proof, trust, cta, ...}   (commercial-video arc vocabulary)
  transition_in in {cut,dissolve,fade_black,wipe,slide,zoom,whip}          (transitions.py vocabulary)
  asset_ref    references an id in taskInfo.assets, or ""                    (no inventing assets)
```

## Evaluator (render-free PROXY fitness) — every metric grounded, none a magic "quality" number
HARD GATES (fail-closed → score 0):
1. **Schema validity** (>=3 shots; each shot well-formed; total seconds within tolerance of target).
2. **Compliance FLOOR** on every caption + baked text — reuse the production floor via the existing subprocess
   probe (diacritic medical/guarantee terms). Semantic judge is a later add, same as COPY.

SOFT metrics (0..1) — each cites the spec it comes from, thresholds are documented HEURISTICS (tunable), never
claimed as truth:
- **arc** — expected beats present + ordered (opening first … cta last, ≥1 benefit, some trust/proof). Grounds:
  commercial-video narrative arc.
- **pacing** — total within ±20% of target; avg shot in a sane band; duration VARIANCE > 0 (anti-uniform).
  Grounds: [ref-video-technique] (xem `docs/memory-glossary.md`) (quick pacing/staggered), [taste-guardrail] (anti-"máy móc").
- **transition_fit** — not all-identical; opening isn't a hard cut; cta settles (fade_black); variety count.
  Grounds: `transitions.select_transition` intent + adaptive-design gap #1.
- **caption_craft** — benefit coverage (captions mention brief benefits), NO AI-slop superlatives, VN diacritics,
  on-screen length sane. Grounds: [taste-guardrail] + [clip-quality-bar-and-baked-text].
- **asset_grounding** — fraction of shots referencing PROVIDED assets; penalize invented refs + over-reuse of one
  asset. Grounds: [match-listing-visual-identity] (use THIS listing's assets, no cross-product).
- **anti_slop** — penalize duplicate captions + fully-templated uniformity (all shots same dur/transition).
  Grounds: [taste-guardrail].

PENALTIES: cost_usd + latency_s (same as COPY). Aggregate = documented weighted sum of soft metrics − penalties,
gated by the two hard gates. STRUCTURED result + `bootstrap_ci` (reused). Honest proxy caveat printed in report.

## Small refactor to reuse the loop
`search.evaluate_candidate` currently hardwires COPY's `evaluate_output`. Generalize it to accept an injected
`evaluate_fn(output, task, *, cost_usd, latency_s)` so BOTH domains share the identical generate→validate→sandbox
→evaluate→archive loop. COPY passes its evaluator; VIDEO-PLAN passes its own. (One clean change, TDD-covered.)

## Toy dataset + regression cases
- `TOY_BRIEFS` (2–3 ProductBriefs: Eveline Aloe, a Vitamin C serum, an SPF — reuse real product facts).
- `REGRESSION_BAD_PLANS` that MUST be caught: single_shot (schema/arc), no_cta, over_length (pacing/hard),
  medical caption (compliance fail-closed), all-identical transitions + duplicate captions (anti-slop/taste),
  invented asset refs (asset_grounding).

## Deliverables & order (superpowers TDD, mirrors P0)
1. TDD `schemas.py` (VideoPlan validate). 2. TDD `evaluator.py` (hard gates fail-closed + grounded soft proxies +
regression). 3. TDD generalized `search.evaluate_candidate(evaluate_fn=...)` (COPY tests still green). 4.
`prompt.py` (2 baseline plan-authors + meta-prompt grounded in the specs). 5. `datasets.py`. 6. TDD `search`
loop with FAKE meta+candidate (0 tokens, real sandbox). 7. `run_adas` domain switch (`--domain video_plan`).
8. Real `n_generation=1` (key from env/keyfile, hard `--max-cost`). 9. Structured report + explicit proxy caveat.

## Success criteria (P-DD0)
Sandbox guarantees preserved (reused) · evaluator render-free with fail-closed compliance + schema + grounded
proxies + regression all caught · toy dataset · one real generation reported · **no render in loop, no production
touch, no deploy, `adas_domains` still 0 `pixelle_video` imports** · report states the proxy is guidance, not a
quality certificate.

## Explicitly OUT of scope for P-DD0
Real render / visual scoring in the loop; semantic caption judge (later, like COPY); full NativeReel prop tree;
multi-generation tuning; any auto-apply of a winning plan to a real product.
