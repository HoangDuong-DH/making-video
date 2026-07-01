"""
sandbox — run ONE model-generated candidate safely (offline). Parent side of the mediated-RPC.

Defense in depth: (1) AST allowlist (static_validation) BEFORE spawn; (2) subprocess `python -I -S` with a
SECRET-FREE env + temp cwd + stripped builtins (_runner); (3) wall-clock timeout watchdog that KILLS the child;
(4) LLM access mediated by the parent (child holds no key). Logs code hash + duration + stage.

    run_candidate(code, task, *, timeout_s=10, llm=None, max_llm_calls=8) -> SandboxResult(dict)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from adas_domains.koc_authoring.static_validation import validate_code
from adas_domains.koc_authoring.schemas import SandboxResult

_RUNNER = str(Path(__file__).resolve().parent / "_runner.py")


def _secret_free_env() -> dict:
    """Minimal env for the child — enough to start Python, NOTHING sensitive (no *_API_KEY, no .env)."""
    keep = ("PATH", "SYSTEMROOT", "SystemRoot", "WINDIR", "TEMP", "TMP", "PATHEXT",
            "PYTHONHASHSEED", "LANG", "LC_ALL")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_candidate(code: str, task: dict, *, timeout_s: float = 10.0,
                  llm=None, max_llm_calls: int = 8) -> dict:
    code_hash = hashlib.sha256((code or "").encode("utf-8")).hexdigest()[:16]

    # (1) STATIC allowlist — reject dangerous code before spawning anything
    v = validate_code(code)
    if not v["ok"]:
        return SandboxResult(ok=False, stage="static", reasons=v["reasons"], code_hash=code_hash).model_dump()

    # (2) isolated subprocess, secret-free env, temp cwd
    workdir = tempfile.mkdtemp(prefix="adas_sbx_")
    try:
        proc = subprocess.Popen(
            [sys.executable, "-I", "-S", _RUNNER],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env=_secret_free_env(), cwd=workdir,
        )
    except Exception as e:
        return SandboxResult(ok=False, stage="spawn", reasons=[f"spawn failed: {e}"], code_hash=code_hash).model_dump()

    t0 = time.time()
    killed = {"v": False}

    def _watchdog():
        time.sleep(timeout_s)
        if proc.poll() is None:
            killed["v"] = True
            try:
                proc.kill()
            except Exception:
                pass
    threading.Thread(target=_watchdog, daemon=True).start()

    out_result, calls = None, 0
    try:
        proc.stdin.write(json.dumps({"code": code, "task": task}) + "\n")
        proc.stdin.flush()
        while True:
            line = proc.stdout.readline()
            if not line:          # pipe closed (finished or killed)
                break
            if line.startswith("@@LLMREQ@@"):
                calls += 1
                if llm is None or calls > max_llm_calls:
                    resp = {"text": ""}
                else:
                    try:
                        req = json.loads(line[len("@@LLMREQ@@"):].strip())
                        resp = {"text": str(llm(req.get("prompt", "")))}
                    except Exception as e:
                        resp = {"text": "", "error": str(e)}
                proc.stdin.write("@@LLMRES@@ " + json.dumps(resp) + "\n")
                proc.stdin.flush()
            elif line.startswith("@@RESULT@@"):
                try:
                    out_result = json.loads(line[len("@@RESULT@@"):].strip()).get("output")
                except Exception:
                    out_result = None
                break
    except Exception:
        pass
    finally:
        err_tail = ""
        try:
            if proc.poll() is None:
                proc.kill()
            err_tail = (proc.stderr.read() or "")[-800:]
        except Exception:
            pass

    dur = round(time.time() - t0, 3)
    if killed["v"]:
        return SandboxResult(ok=False, stage="timeout", reasons=[f"exceeded {timeout_s}s wall-clock"],
                             duration_s=dur, code_hash=code_hash, stderr_tail=err_tail).model_dump()
    if out_result is None:
        return SandboxResult(ok=False, stage="error", reasons=["candidate returned no result / crashed"],
                             duration_s=dur, code_hash=code_hash, stderr_tail=err_tail).model_dump()
    return SandboxResult(ok=True, stage="ok",
                         output=out_result if isinstance(out_result, dict) else {"value": out_result},
                         duration_s=dur, code_hash=code_hash, stderr_tail=err_tail).model_dump()
