from pathlib import Path

from pixelle_video.indexing.project_index import generate_project_index
from pixelle_video.indexing.validate import validate_all, validate_orchestrator_dry_run


ROOT = Path(__file__).resolve().parents[2]


def test_project_index_includes_orchestrator_runtime():
    index = generate_project_index(ROOT)

    assert "pixelle/pixelle_video/orchestrator/run_product_video.py" in index[
        "runtime_modules"
    ]
    assert "pixelle_video.orchestrator.run_product_video" in index["module_commands"]


def test_validate_orchestrator_dry_run_returns_no_errors():
    assert validate_orchestrator_dry_run(ROOT) == []


def test_validate_all_includes_orchestrator_dry_run():
    assert [error for error in validate_all(ROOT) if not error.startswith("warn:")] == []
