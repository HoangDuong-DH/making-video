"""
Tests for pixelle_video/paths.py — sibling-studio path resolution + env overrides.

paths.py reads env vars at call-time (os.environ.get inside _env(), invoked fresh on
every remotion_dir()/public_dir()/out_dir() call) — there is no module-level caching,
so monkeypatch.setenv() takes effect immediately without any importlib.reload().
"""
import os

from pixelle_video.paths import remotion_dir, public_dir, out_dir


def test_default_is_sibling_openmontage(monkeypatch):
    # Ensure no override env vars leak in from the outer shell/session.
    monkeypatch.delenv("KOC_REMOTION_DIR", raising=False)
    monkeypatch.delenv("KOC_PUBLIC_DIR", raising=False)
    monkeypatch.delenv("KOC_OUT_DIR", raising=False)

    rd = remotion_dir()
    assert rd.endswith(os.path.join("openmontage", "remotion-composer"))
    assert public_dir() == rd + os.sep + "public"
    assert out_dir().endswith("out")


def test_env_override(monkeypatch):
    monkeypatch.setenv("KOC_REMOTION_DIR", r"X:\eng")
    monkeypatch.delenv("KOC_PUBLIC_DIR", raising=False)
    monkeypatch.delenv("KOC_OUT_DIR", raising=False)

    assert remotion_dir() == r"X:\eng"
    assert public_dir() == r"X:\eng\public"
    assert out_dir() == r"X:\eng\out"
