"""Backup paid assets + learning data that live in gitignored areas by design.

Per docs/superpowers/specs/2026-07-04-product-authoring-guardrails-amendment.md
("Backup Is Required For Paid Assets And Learning Data"), these are the things
that cost money or learning history if lost:

  1. pixelle/runs/                       — run reports + eval_store.jsonl (ADAS learning data)
  2. openmontage/remotion-composer/public/ — media only (*.wav *.mp3 *.png *.mp4):
                                            generated VO, paid AI clips, cutouts
  3. pixelle/data/*.json + pixelle/*.json  — registries + brain data (cheap, but
                                            included for a complete restore set)

Usage (from repo root):
    python tools/backup_studio.py [--dest <dir>] [--dry-run]

Default dest: D:\\KOC-Backup\\<YYYYMMDDTHHMMSS>\\
Copies preserve the repo-relative directory structure. Pure stdlib.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Repo root is resolved from this file's location (tools/ sits at repo root).
REPO_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DEST_BASE = Path(r"D:\KOC-Backup")

PUBLIC_MEDIA_SUFFIXES = {".wav", ".mp3", ".png", ".mp4"}


def _collect_sources(root: Path) -> list[Path]:
    """Return absolute paths of every file that belongs in the backup."""
    files: list[Path] = []

    # 1. pixelle/runs/ — everything (run reports, eval_store.jsonl)
    runs_dir = root / "pixelle" / "runs"
    if runs_dir.is_dir():
        files.extend(p for p in sorted(runs_dir.rglob("*")) if p.is_file())

    # 2. remotion public/ — media files only
    public_dir = root / "openmontage" / "remotion-composer" / "public"
    if public_dir.is_dir():
        files.extend(
            p
            for p in sorted(public_dir.rglob("*"))
            if p.is_file() and p.suffix.lower() in PUBLIC_MEDIA_SUFFIXES
        )

    # 3. pixelle/data/*.json + pixelle/*.json (non-recursive)
    for json_dir in (root / "pixelle" / "data", root / "pixelle"):
        if json_dir.is_dir():
            files.extend(p for p in sorted(json_dir.glob("*.json")) if p.is_file())

    return files


def run_backup(root: Path, dest: Path, dry_run: bool = False) -> dict:
    """Backup studio assets from `root` into `dest`, preserving relative paths.

    Returns a summary dict: count, total_bytes, dest, files (relative), errors.
    Individual file failures (locked/vanished files) are warned and skipped —
    they never abort the batch.
    """
    root = Path(root)
    dest = Path(dest)

    copied: list[str] = []
    errors: list[str] = []
    total_bytes = 0

    for src in _collect_sources(root):
        rel = src.relative_to(root)
        try:
            size = src.stat().st_size
            if not dry_run:
                target = dest / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, target)
            copied.append(rel.as_posix())
            total_bytes += size
        except OSError as exc:
            msg = f"{rel.as_posix()}: {exc}"
            errors.append(msg)
            print(f"WARN skip {msg}")

    return {
        "count": len(copied),
        "total_bytes": total_bytes,
        "dest": str(dest),
        "files": copied,
        "errors": errors,
        "dry_run": dry_run,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Backup paid assets + learning data (runs/, public media, registries)."
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=None,
        help=r"Destination dir (default: D:\KOC-Backup\<YYYYMMDDTHHMMSS>)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List files + total size only; copy nothing.",
    )
    args = parser.parse_args(argv)

    dest = args.dest or DEFAULT_DEST_BASE / datetime.now().strftime("%Y%m%dT%H%M%S")
    summary = run_backup(REPO_ROOT, dest, dry_run=args.dry_run)

    mode = "DRY-RUN (nothing copied)" if summary["dry_run"] else "BACKUP DONE"
    if summary["dry_run"]:
        for rel in summary["files"]:
            print(rel)
    mb = summary["total_bytes"] / (1024 * 1024)
    print(f"[{mode}] {summary['count']} files, {mb:.1f} MB -> {summary['dest']}")
    if summary["errors"]:
        print(f"{len(summary['errors'])} file(s) skipped with warnings (see above).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
