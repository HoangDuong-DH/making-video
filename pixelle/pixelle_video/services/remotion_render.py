"""
RemotionRenderService — the Pixelle × OpenMontage RENDER BRIDGE.

Turns a ShotPlan (+ optional AssetManifest) into a premium MP4 by shelling the OpenMontage
Remotion engine:  `npx remotion render src/index.tsx CommercialFilm <out> --props=<plan>.json`

Design (per PIXELLE_INTEGRATION_HANDOFF.md, Phase 1 — the render bridge):
- Pixelle and OpenMontage never import each other's code. They speak only through JSON
  (ShotPlan/AssetManifest) + a subprocess. This service is the ONLY coupling point.
- The Remotion `CommercialFilm` composition is generic & Zod-parameterised; this service
  feeds it props. With no props it renders its registered defaultProps (the Velvet baseline).
- Remotion's staticFile() only resolves assets under remotion-composer/public/, so the
  service stages every AssetManifest file into public/ and the ShotPlan must reference bare
  filenames.

Returns {"video_segment_path": <out>, "duration": <s>} so it conforms to the same downstream
contract a FrameProcessor frame produces; for the commercial_vn pipeline this single MP4 is
the final video (no concat).
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Optional

# Default location of the OpenMontage Remotion engine (override via env or constructor/config).
# Resolved LAZILY inside __init__ (audit A-L6: freezing it at import time made KOC_REMOTION_DIR set after
# import silently ignored).
from pixelle_video.paths import remotion_dir as _default_remotion_dir


class RemotionRenderService:
    def __init__(self, core: Any = None, remotion_dir: Optional[str] = None):
        self.core = core
        self.remotion_dir = Path(
            remotion_dir
            or os.environ.get("REMOTION_COMPOSER_DIR")
            or _default_remotion_dir()
        )
        self.public_dir = self.remotion_dir / "public"
        self.entry = "src/index.tsx"

    # ── npx resolution (Windows ships npx.cmd; Linux/mac ship npx) ──
    def _npx(self) -> str:
        for cand in ("npx.cmd", "npx"):
            p = shutil.which(cand)
            if p:
                return p
        return "npx.cmd" if os.name == "nt" else "npx"

    # ── stage AssetManifest files into public/ so staticFile() resolves them ──
    def _stage_assets(self, asset_manifest: Optional[dict]) -> list[str]:
        staged: list[str] = []
        if not asset_manifest:
            return staged

        def copy_in(src: str):
            sp = Path(src)
            if sp.is_absolute() and sp.exists() and sp.is_file():
                self.public_dir.mkdir(parents=True, exist_ok=True)
                dst = self.public_dir / sp.name
                if (not dst.exists()) or dst.stat().st_mtime < sp.stat().st_mtime:
                    shutil.copy2(sp, dst)
                staged.append(sp.name)

        for group in asset_manifest.values():
            if isinstance(group, dict):
                for v in group.values():
                    if isinstance(v, str):
                        copy_in(v)
            elif isinstance(group, str):
                copy_in(group)
        return staged

    def _probe_duration(self, path: str) -> Optional[float]:
        try:
            r = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "csv=p=0", path],
                capture_output=True, text=True,
            )
            return float(r.stdout.strip())
        except Exception:
            return None

    # ── synchronous render (subprocess.run) ──
    def render_sync(
        self,
        shot_plan: Optional[dict],
        *,
        out_path: str,
        asset_manifest: Optional[dict] = None,
        composition: str = "NativeReel",   # core engine; pass explicitly for CommercialFilm/other (legacy)
        concurrency: int = 2,   # footage comps (6+ OffthreadVideo) render fine at 2; 4 only for image-only
        still_frame: Optional[int] = None,
        timeout: int = 1200,
    ) -> dict:
        if not self.remotion_dir.exists():
            raise FileNotFoundError(f"Remotion engine not found at {self.remotion_dir}")

        self._stage_assets(asset_manifest)

        out_path = str(Path(out_path).resolve())
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)

        props_path = None
        if shot_plan is not None:
            fd, props_path = tempfile.mkstemp(suffix=".json", prefix="shotplan_")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(shot_plan, f, ensure_ascii=False)

        npx = self._npx()
        if still_frame is not None:
            argv = [npx, "remotion", "still", self.entry, composition, out_path,
                    f"--frame={still_frame}", "--log=error"]
        else:
            argv = [npx, "remotion", "render", self.entry, composition, out_path,
                    f"--concurrency={concurrency}", "--log=error"]
        if props_path:
            argv.insert(6 if still_frame is not None else 6, f"--props={props_path}")

        try:
            proc = subprocess.run(
                argv, cwd=str(self.remotion_dir),
                capture_output=True, text=True, timeout=timeout,
            )
        finally:
            if props_path and os.path.exists(props_path):
                try:
                    os.remove(props_path)
                except OSError:
                    pass

        if proc.returncode != 0:
            raise RuntimeError(
                f"remotion {'still' if still_frame is not None else 'render'} failed "
                f"(exit {proc.returncode}). stderr tail:\n{proc.stderr[-2000:]}"
            )

        return {
            "video_segment_path": out_path,
            "duration": self._probe_duration(out_path) if still_frame is None else None,
            "composition": composition,
            "argv": argv,
        }

    # ── async wrapper (Pixelle pipelines are async); offloads the blocking subprocess ──
    async def __call__(self, shot_plan: Optional[dict], *, out_path: str, **kw) -> dict:
        return await asyncio.to_thread(self.render_sync, shot_plan, out_path=out_path, **kw)


# ── smoke test: render one still of the CORE NativeReel engine via the service (proves the whole chain) ──
if __name__ == "__main__":
    svc = RemotionRenderService()
    out = Path(tempfile.gettempdir()) / "nativereel_service_smoke.png"
    res = svc.render_sync(None, out_path=str(out), composition="NativeReel", still_frame=120)
    print("RENDERED:", res["video_segment_path"])
    print("EXISTS  :", Path(res["video_segment_path"]).exists())
    print("ARGV    :", " ".join(res["argv"]))
