"""ADAS P0 — static AST allowlist. Success criterion: block os/subprocess/socket/urllib/open/eval/exec/import."""
from adas_domains.koc_authoring.static_validation import validate_code

FORWARD = "def forward(self, taskInfo):\n    return {'headline':'a','body':'b','cta':'c'}\n"


def test_clean_forward_ok():
    assert validate_code(FORWARD)["ok"] is True

def test_allowed_imports_ok():
    assert validate_code("def forward(self, taskInfo):\n    import json, re\n    from collections import Counter\n    return {}\n")["ok"] is True

def test_import_os_blocked():
    assert validate_code("def forward(self, taskInfo):\n    import os\n    return os.getcwd()\n")["ok"] is False

def test_import_subprocess_blocked():
    assert validate_code("def forward(self, taskInfo):\n    import subprocess\n    return 1\n")["ok"] is False

def test_import_socket_blocked():
    assert validate_code("def forward(self, taskInfo):\n    import socket\n    return 1\n")["ok"] is False

def test_from_urllib_blocked():
    assert validate_code("def forward(self, taskInfo):\n    from urllib.request import urlopen\n    return 1\n")["ok"] is False

def test_open_blocked():
    assert validate_code("def forward(self, taskInfo):\n    return open('x.txt').read()\n")["ok"] is False

def test_eval_blocked():
    assert validate_code("def forward(self, taskInfo):\n    return eval('1+1')\n")["ok"] is False

def test_exec_blocked():
    assert validate_code("def forward(self, taskInfo):\n    exec('x=1')\n    return 1\n")["ok"] is False

def test_import_builtin_blocked():
    assert validate_code("def forward(self, taskInfo):\n    return __import__('os').listdir('.')\n")["ok"] is False

def test_dunder_escape_blocked():
    assert validate_code("def forward(self, taskInfo):\n    return ().__class__.__bases__[0].__subclasses__()\n")["ok"] is False

def test_requires_forward_name():
    assert validate_code("def other(self, taskInfo):\n    return 1\n")["ok"] is False

def test_multiple_top_level_blocked():
    assert validate_code("x = 1\ndef forward(self, taskInfo):\n    return {}\n")["ok"] is False

def test_bad_signature_blocked():
    assert validate_code("def forward(self, x):\n    return {}\n")["ok"] is False

def test_syntax_error_reported():
    r = validate_code("def forward(self, taskInfo)\n    return 1")
    assert r["ok"] is False and any("Syntax" in x for x in r["reasons"])
