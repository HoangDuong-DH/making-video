from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_adaptive_export_spec_is_marked_as_planner_wip():
    text = (
        ROOT
        / "docs/superpowers/specs/2026-07-04-adaptive-multi-agent-video-export-design.md"
    ).read_text(encoding="utf-8")

    assert "implemented as a planner/report layer" in text
    assert "runtime orchestration" in text
    assert "2026-07-04-e2e-orchestrator-foundation-design.md" in text


def test_superpowers_index_links_adaptive_and_e2e_specs():
    text = (ROOT / "docs/superpowers/INDEX.md").read_text(encoding="utf-8")

    assert "2026-07-04-e2e-orchestrator-foundation-design.md" in text
    assert "SPEC REVIEW FIXES APPLIED" in text
    assert "2026-07-04-adaptive-multi-agent-video-export-design.md" in text
    assert "PLANNER DONE" in text
