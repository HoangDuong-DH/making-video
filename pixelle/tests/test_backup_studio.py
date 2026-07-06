"""Tests for tools/backup_studio.py (backup of paid assets + learning data).

Builds a FAKE repo tree in tmp_path — never touches the real repo.
"""

import importlib.util
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_SCRIPT = ROOT / "tools" / "backup_studio.py"

_spec = importlib.util.spec_from_file_location("backup_studio", _SCRIPT)
backup_studio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(backup_studio)

run_backup = backup_studio.run_backup


def _make_fake_repo(root: Path) -> dict:
    """Create a minimal fake studio tree. Returns expected relative paths."""
    runs = root / "pixelle" / "runs"
    (runs / "snail_serum" / "run_001").mkdir(parents=True)
    (runs / "eval_store.jsonl").write_text('{"run": 1}\n', encoding="utf-8")
    (runs / "snail_serum" / "run_001" / "report.json").write_text("{}", encoding="utf-8")

    public = root / "openmontage" / "remotion-composer" / "public"
    (public / "angles").mkdir(parents=True)
    (public / "vo_hero.wav").write_bytes(b"RIFF" + b"\x00" * 60)
    (public / "vo_hero_p.mp3").write_bytes(b"ID3" + b"\x00" * 30)
    (public / "serum_ai_hero.mp4").write_bytes(b"\x00" * 128)
    (public / "angles" / "bottle.png").write_bytes(b"\x89PNG" + b"\x00" * 20)
    (public / "_hero_url.txt").write_text("http://x", encoding="utf-8")  # excluded
    (public / "notes.md").write_text("skip me", encoding="utf-8")  # excluded

    data = root / "pixelle" / "data"
    data.mkdir(parents=True)
    (data / "products.index.json").write_text("{}", encoding="utf-8")
    (root / "pixelle" / "aloe_brain_authored.json").write_text("{}", encoding="utf-8")
    (root / "pixelle" / "README.md").write_text("skip", encoding="utf-8")  # excluded

    expected = [
        "pixelle/runs/eval_store.jsonl",
        "pixelle/runs/snail_serum/run_001/report.json",
        "openmontage/remotion-composer/public/vo_hero.wav",
        "openmontage/remotion-composer/public/vo_hero_p.mp3",
        "openmontage/remotion-composer/public/serum_ai_hero.mp4",
        "openmontage/remotion-composer/public/angles/bottle.png",
        "pixelle/data/products.index.json",
        "pixelle/aloe_brain_authored.json",
    ]
    total = sum((root / p).stat().st_size for p in expected)
    return {"expected": expected, "total_bytes": total}


def test_backup_copies_expected_files_preserving_structure(tmp_path):
    root = tmp_path / "repo"
    info = _make_fake_repo(root)
    dest = tmp_path / "backup"

    summary = run_backup(root, dest, dry_run=False)

    for rel in info["expected"]:
        assert (dest / rel).is_file(), f"missing in backup: {rel}"
    # excluded files must NOT be copied
    assert not (dest / "openmontage/remotion-composer/public/_hero_url.txt").exists()
    assert not (dest / "openmontage/remotion-composer/public/notes.md").exists()
    assert not (dest / "pixelle/README.md").exists()

    assert summary["count"] == len(info["expected"])
    assert summary["total_bytes"] == info["total_bytes"]
    assert summary["errors"] == []
    assert Path(summary["dest"]) == dest


def test_dry_run_lists_but_does_not_copy(tmp_path):
    root = tmp_path / "repo"
    info = _make_fake_repo(root)
    dest = tmp_path / "backup"

    summary = run_backup(root, dest, dry_run=True)

    assert summary["count"] == len(info["expected"])
    assert summary["total_bytes"] == info["total_bytes"]
    # nothing copied — dest not created at all
    assert not dest.exists()


def test_missing_source_dirs_do_not_crash(tmp_path):
    root = tmp_path / "empty_repo"
    root.mkdir()
    dest = tmp_path / "backup"

    summary = run_backup(root, dest, dry_run=False)

    assert summary["count"] == 0
    assert summary["total_bytes"] == 0
    assert summary["errors"] == []


def test_locked_file_warns_but_batch_continues(tmp_path, monkeypatch, capsys):
    root = tmp_path / "repo"
    info = _make_fake_repo(root)
    dest = tmp_path / "backup"

    real_copy2 = shutil.copy2
    locked = root / "openmontage" / "remotion-composer" / "public" / "serum_ai_hero.mp4"

    def flaky_copy2(src, dst, **kw):
        if Path(src) == locked:
            raise PermissionError("file is locked by another process")
        return real_copy2(src, dst, **kw)

    monkeypatch.setattr(backup_studio.shutil, "copy2", flaky_copy2)

    summary = run_backup(root, dest, dry_run=False)  # must not raise

    assert summary["count"] == len(info["expected"]) - 1
    assert len(summary["errors"]) == 1
    assert "serum_ai_hero.mp4" in summary["errors"][0]
    # the rest of the batch still landed
    assert (dest / "pixelle/runs/eval_store.jsonl").is_file()
    assert (dest / "openmontage/remotion-composer/public/vo_hero.wav").is_file()
    out = capsys.readouterr().out
    assert "WARN" in out
