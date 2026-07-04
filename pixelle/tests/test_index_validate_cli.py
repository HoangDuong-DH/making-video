import subprocess
from pathlib import Path

from pixelle_video.indexing.validate import validate_all


ROOT = Path(__file__).resolve().parents[2]


def test_validate_all_returns_no_errors():
    assert validate_all(ROOT) == []


def test_validate_module_cli_exits_zero():
    result = subprocess.run(
        [str(ROOT / "pixelle/.venv/Scripts/python.exe"), "-m", "pixelle_video.indexing.validate"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "INDEX VALIDATION: OK" in result.stdout
