"""
static_validation — AST allowlist gate: FIRST line of sandbox defense, BEFORE any exec.

Rejects model-generated candidate code that could touch the OS / network / filesystem / secrets, or escape via
dunder tricks — deterministic, 0-token, testable. A candidate must be exactly ONE top-level `def forward(self,
taskInfo)`; imports are ALLOWLISTED (deny-by-default); dangerous builtins/dunder attrs are blocked.

    validate_code(code: str) -> {"ok": bool, "reasons": [str]}
"""
from __future__ import annotations

import ast

# imports the candidate MAY use (deny-by-default: anything else is rejected)
ALLOWED_MODULES = {
    "json", "math", "re", "random", "collections", "itertools", "functools",
    "string", "typing", "statistics", "datetime", "textwrap", "dataclasses",
}
# never allowed even if someone loosens the allowlist
DENIED_MODULES = {
    "os", "sys", "subprocess", "socket", "shutil", "urllib", "requests", "httpx", "http",
    "ftplib", "smtplib", "ctypes", "multiprocessing", "threading", "importlib", "builtins",
    "pathlib", "glob", "tempfile", "pickle", "marshal", "asyncio", "signal", "resource",
    "pty", "fcntl", "mmap", "webbrowser", "platform", "getpass", "pwd",
}
DENIED_CALLS = {"eval", "exec", "compile", "open", "__import__", "input",
                "globals", "locals", "vars", "breakpoint", "memoryview", "getattr", "setattr", "delattr"}
DENIED_DUNDERS = {"__globals__", "__builtins__", "__import__", "__subclasses__", "__bases__",
                  "__mro__", "__class__", "__dict__", "__code__", "__closure__", "__getattribute__",
                  "__reduce__", "__reduce_ex__", "__loader__", "__spec__", "__init_subclass__", "__base__"}


def validate_code(code: str) -> dict:
    reasons: list[str] = []
    if not isinstance(code, str) or not code.strip():
        return {"ok": False, "reasons": ["empty code"]}
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"ok": False, "reasons": [f"SyntaxError: {e}"]}

    # exactly ONE top-level `def forward(self, taskInfo)`
    top = tree.body
    fdefs = [n for n in top if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if len(top) != 1 or len(fdefs) != 1 or fdefs[0].name != "forward":
        reasons.append("code must be EXACTLY one top-level `def forward(self, taskInfo)` and nothing else")
    else:
        argnames = [a.arg for a in fdefs[0].args.args]
        if argnames[:2] != ["self", "taskInfo"]:
            reasons.append("forward signature must be `forward(self, taskInfo)`")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mod = a.name.split(".")[0]
                if mod in DENIED_MODULES or mod not in ALLOWED_MODULES:
                    reasons.append(f"import '{a.name}' not allowed (allowlist: {sorted(ALLOWED_MODULES)})")
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0]
            if mod in DENIED_MODULES or mod not in ALLOWED_MODULES:
                reasons.append(f"`from {node.module} import ...` not allowed")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in DENIED_CALLS:
                reasons.append(f"call to '{node.func.id}()' not allowed")
        elif isinstance(node, ast.Attribute):
            if node.attr in DENIED_DUNDERS or (node.attr.startswith("__") and node.attr.endswith("__")):
                reasons.append(f"dunder attribute '.{node.attr}' not allowed")
        elif isinstance(node, ast.Name) and node.id in DENIED_CALLS:
            # bare reference to a denied builtin (e.g. passing `eval` around)
            reasons.append(f"reference to '{node.id}' not allowed")

    # de-dupe, keep order
    seen, uniq = set(), []
    for r in reasons:
        if r not in seen:
            seen.add(r); uniq.append(r)
    return {"ok": len(uniq) == 0, "reasons": uniq}
