import pathlib
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

# make `import pixelle_video...` resolvable even without an editable install
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))


@pytest.fixture
def cleanup_run_dir():
    created: list[Path] = []

    def _cleanup(run_id: str, product_id: str = "snail_serum") -> None:
        run_dir = ROOT / "pixelle" / "runs" / product_id / run_id
        if run_dir.exists():
            shutil.rmtree(run_dir)
        created.append(run_dir)

    yield _cleanup

    for run_dir in created:
        if run_dir.exists():
            shutil.rmtree(run_dir)
