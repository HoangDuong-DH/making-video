"""
CommercialVNPipeline — Shopee VN commercial product videos via the OpenMontage Remotion bridge.

Whole-film render (NOT per-frame): the BrandFilm9-grade craft (cross-shot designed transitions,
karaoke word-pop, SFX-on-cuts, GradeOverlay) is intrinsically whole-timeline, so this pipeline
hands a complete ShotPlan to the generic `CommercialFilm` Remotion composition via
core.remotion_render and the single returned MP4 IS the final video (no concat).

PHASE 1 (done): ShotPlan (dict or .json) → MP4.
PHASE 2 (deferred per PIXELLE_INTEGRATION_HANDOFF.md): ProductBrief → LLM(commercial-video.md skill)
  → ShotPlan, with TẦNG 7 compliance + multi-agent review gate before render.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Callable, Optional

from loguru import logger

from pixelle_video.pipelines.base import BasePipeline


class CommercialVNPipeline(BasePipeline):
    async def __call__(
        self,
        text: str = "",
        progress_callback: Optional[Callable] = None,
        *,
        shot_plan: Optional[dict] = None,
        shot_plan_path: Optional[str] = None,
        content_spec: Optional[dict] = None,
        content_spec_path: Optional[str] = None,
        aligner: str = "silence",
        asset_manifest: Optional[dict] = None,
        task_id: Optional[str] = None,
        composition: str = "CommercialFilm",
        concurrency: int = 2,
        **kwargs,
    ):
        # Authoring flow: ContentSpec (text+assets, NO frame numbers) → compliance lint (fail-closed)
        # → auto-timing compiler → ShotPlan. Or accept a ready ShotPlan directly.
        if shot_plan is None and content_spec is None and content_spec_path:
            with open(content_spec_path, encoding="utf-8-sig") as f:
                content_spec = json.load(f)
        if shot_plan is None and content_spec is not None:
            from pixelle_video.services.compliance import lint
            from pixelle_video.services.shotplan_compiler import compile_shotplan
            rep = lint(content_spec)
            for w in rep["warnings"]:
                logger.warning(f"⚠️ compliance: {w}")
            if not rep["ok"]:
                raise ValueError("Compliance BLOCKED (fix the script):\n  " + "\n  ".join(rep["errors"]))
            logger.info("🛡️ compliance passed; compiling auto-timed ShotPlan…")
            shot_plan = compile_shotplan(content_spec, aligner=aligner)
        if shot_plan is None and shot_plan_path:
            with open(shot_plan_path, encoding="utf-8-sig") as f:
                shot_plan = json.load(f)
        if shot_plan is None:
            raise NotImplementedError(
                "commercial_vn needs a ContentSpec (content_spec=/content_spec_path=) or a ready "
                "ShotPlan (shot_plan=/shot_plan_path=). The ProductBrief→LLM→ContentSpec brain is "
                "the next phase."
            )

        rr = getattr(self.core, "remotion_render", None)
        if rr is None:
            raise RuntimeError("Remotion render bridge (core.remotion_render) is not available.")

        task_id = task_id or "commercial"
        out = str(Path("output") / task_id / "final.mp4")

        logger.info(f"🎬 commercial_vn: rendering {composition} → {out}")
        self._report_progress(progress_callback, "render_start", 0.1)
        res = await rr(
            shot_plan, out_path=out, asset_manifest=asset_manifest,
            composition=composition, concurrency=concurrency,
        )
        self._report_progress(progress_callback, "render_done", 1.0)

        path = res["video_segment_path"]
        size = os.path.getsize(path) if os.path.exists(path) else 0
        logger.info(f"✅ commercial_vn done: {path} ({size/1_048_576:.1f} MB, {res.get('duration')}s)")
        return {
            "video_path": path,
            "duration": res.get("duration"),
            "file_size": size,
            "composition": composition,
        }
