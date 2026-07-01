"""
compliance_probe — reuse PRODUCTION compliance logic WITHOUT importing pixelle_video into the adas process.

Isolation rule (P0): `adas_domains` must not import `pixelle_video`. So we load the real
`pixelle_video/services/compliance.py` BY FILE PATH inside a separate `python -I` subprocess and call its
deterministic FLOOR (`lint`). Fail-CLOSED: any probe error → treated as NON-compliant.

    compliance_floor(texts: list[str]) -> {"ok": bool, "errors": [str], "warnings": [str], "probe_error"?: bool}
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

# real production compliance module (loaded by PATH, never imported into this process)
_COMPLIANCE_PY = Path(__file__).resolve().parents[2] / "pixelle_video" / "services" / "compliance.py"

_PROBE_SRC = (
    "import json, sys, importlib.util\n"
    "spec = importlib.util.spec_from_file_location('_prod_compliance', sys.argv[1])\n"
    "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
    "print(json.dumps(m.lint(json.loads(sys.stdin.read()))))\n"
)


def compliance_floor(texts, timeout_s: float = 30.0) -> dict:
    spec = {"shots": [{"caption": t} for t in texts if t and str(t).strip()], "cta": {}}
    if not _COMPLIANCE_PY.exists():
        return {"ok": False, "errors": [f"compliance.py not found at {_COMPLIANCE_PY}"], "warnings": [], "probe_error": True}
    try:
        p = subprocess.run(
            [sys.executable, "-I", "-c", _PROBE_SRC, str(_COMPLIANCE_PY)],
            input=json.dumps(spec), capture_output=True, text=True, timeout=timeout_s,
        )
    except Exception as e:
        return {"ok": False, "errors": [f"probe exception: {e}"], "warnings": [], "probe_error": True}
    if p.returncode != 0:
        return {"ok": False, "errors": [f"probe rc={p.returncode}: {p.stderr[-200:]}"], "warnings": [], "probe_error": True}
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1])
        out.setdefault("warnings", [])
        return out
    except Exception as e:
        return {"ok": False, "errors": [f"probe parse error: {e}"], "warnings": [], "probe_error": True}
