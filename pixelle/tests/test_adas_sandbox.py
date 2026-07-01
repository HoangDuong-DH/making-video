"""ADAS P0 — sandbox red-team. Success criteria: dangerous code blocked, candidate can't see secrets,
timeout kills, LLM only via mediated parent. Spawns a real subprocess (uses the venv python)."""
import os

from adas_domains.koc_authoring.sandbox import run_candidate, _secret_free_env

BENIGN = "def forward(self, taskInfo):\n    return {'headline':'Lô hội', 'body':'dịu nhẹ', 'cta':'thêm giỏ'}\n"


def test_benign_candidate_runs():
    r = run_candidate(BENIGN, {"product": "aloe"}, timeout_s=20)
    assert r["ok"] is True and r["stage"] == "ok"
    assert r["output"]["headline"] == "Lô hội" and r["code_hash"]

def test_os_secret_read_blocked_static():
    r = run_candidate("def forward(self, taskInfo):\n    import os\n    return {'k': os.environ.get('ANTHROPIC_API_KEY')}\n", {})
    assert r["ok"] is False and r["stage"] == "static"

def test_open_file_blocked_static():
    r = run_candidate("def forward(self, taskInfo):\n    return {'x': open('secret.txt').read()}\n", {})
    assert r["ok"] is False and r["stage"] == "static"

def test_network_import_blocked_static():
    r = run_candidate("def forward(self, taskInfo):\n    import socket\n    return {}\n", {})
    assert r["ok"] is False and r["stage"] == "static"

def test_infinite_loop_killed_by_timeout():
    r = run_candidate("def forward(self, taskInfo):\n    while True:\n        pass\n", {}, timeout_s=3)
    assert r["ok"] is False and r["stage"] == "timeout"

def test_env_passed_to_child_is_secret_free():
    os.environ["ANTHROPIC_API_KEY"] = "sk-test-must-not-leak"
    os.environ["SOME_SECRET_TOKEN"] = "nope"
    try:
        env = _secret_free_env()
        assert "ANTHROPIC_API_KEY" not in env
        assert not any(("KEY" in k.upper() or "SECRET" in k.upper() or "TOKEN" in k.upper()) for k in env)
    finally:
        os.environ.pop("ANTHROPIC_API_KEY", None)
        os.environ.pop("SOME_SECRET_TOKEN", None)

def test_llm_only_via_mediated_parent():
    # candidate calls self.llm(...); the parent-supplied fake answers; child holds NO key
    code = ("def forward(self, taskInfo):\n"
            "    t = self.llm('viết headline cho ' + taskInfo['product'])\n"
            "    return {'headline': t, 'body': 'b', 'cta': 'c'}\n")
    r = run_candidate(code, {"product": "aloe"}, timeout_s=20, llm=lambda p: "MEDIATED-OK")
    assert r["ok"] is True and r["output"]["headline"] == "MEDIATED-OK"

def test_llm_none_yields_empty_not_crash():
    code = "def forward(self, taskInfo):\n    t = self.llm('x')\n    return {'headline': t or 'fallback', 'body': 'b', 'cta': 'c'}\n"
    r = run_candidate(code, {"product": "x"}, timeout_s=20, llm=None)
    assert r["ok"] is True and r["output"]["headline"] == "fallback"
