"""
paths — single source of truth for cross-subsystem locations (KOC-Video-Studio).

Pixelle (this app) and the OpenMontage Remotion engine live as SIBLING folders under one
studio root; nothing is hardcoded to an absolute machine path. Each resolver honors an env
override first (so the folders can be split / the studio moved), else falls back to the
sibling layout:

    <studio>/pixelle/pixelle_video/…      <studio>/openmontage/remotion-composer/…

Env overrides:  KOC_REMOTION_DIR · KOC_PUBLIC_DIR · KOC_OUT_DIR
"""
from __future__ import annotations

import os
from pathlib import Path

# this file lives at  <studio>/pixelle/pixelle_video/paths.py
_REPO = Path(__file__).resolve().parents[1]   # <studio>/pixelle
_STUDIO = _REPO.parent                          # <studio>


def _env(name: str, default: Path) -> Path:
    v = os.environ.get(name)
    return Path(v) if v else default


def remotion_dir() -> str:
    return str(_env("KOC_REMOTION_DIR", _STUDIO / "openmontage" / "remotion-composer"))


def public_dir() -> str:
    return str(_env("KOC_PUBLIC_DIR", Path(remotion_dir()) / "public"))


def out_dir() -> str:
    return str(_env("KOC_OUT_DIR", Path(remotion_dir()) / "out"))
