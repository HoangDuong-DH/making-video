# Pixelle×OpenMontage integration — bridge code (MIRROR)

Canonical location is the **Pixelle-Video** repo (pixelle_video/...), which is not git-tracked
locally — these are mirrored here so the integration work is version-controlled with OpenMontage.

- `services/remotion_render.py` — the render bridge (ShotPlan/data + composition → MP4 via `npx remotion`).
- `services/shotplan_compiler.py` — auto-timing (de-timed ContentSpec → ShotPlan).
- `services/compliance.py` — VN Shopee hard compliance gate (lint).
- `pipelines/commercial_vn.py` — ContentSpec → lint → compile → render (CommercialFilm or NativeReel).
- `pipelines/native_koc.py` — DATA-DRIVEN native-KOC: data dict → `NativeReel` via the bridge.
- `pipelines/brief_to_native.py` — PHASE 2 brain: ProductBrief → LLM authors NativeReel data → compliance → render.

These import `pixelle_video.*` so they run from the Pixelle repo, not here. See `docs/PIXELLE_INTEGRATION_HANDOFF.md`.
