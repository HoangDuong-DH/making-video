"""
_runner — the SUBPROCESS child that actually exec's candidate code. Launched by sandbox.run_candidate via
`python -I -S _runner.py` with a SECRET-FREE env and a temp cwd. Second line of defense (after the parent's
AST allowlist): a stripped __builtins__ (no open/eval/exec/compile/input), no os/network in scope, and LLM
access only via a MEDIATED stdin/stdout RPC (the parent does the real, budgeted call — the child never holds a key).

Protocol (line-based JSON over stdio):
  parent -> child (stdin, first line):  {"code": "...", "task": {...}}
  child  -> parent (stdout):  "@@LLMREQ@@ {\"prompt\": ...}"   (child asks for an LLM completion)
  parent -> child (stdin):    "@@LLMRES@@ {\"text\": ...}"
  child  -> parent (stdout):  "@@RESULT@@ {\"output\": <forward() return>}"   (done)
"""
import builtins as _b
import json
import sys

# stripped builtins — NO open/eval/exec/compile/input/breakpoint/getattr/setattr/delattr/globals/locals/vars
_SAFE_BUILTIN_NAMES = [
    "abs", "all", "any", "bool", "dict", "divmod", "enumerate", "filter", "float", "format",
    "frozenset", "hasattr", "hash", "int", "isinstance", "issubclass", "iter", "len", "list",
    "map", "max", "min", "next", "print", "range", "repr", "reversed", "round", "set", "slice",
    "sorted", "str", "sum", "tuple", "zip", "bytes", "chr", "ord",
    "Exception", "ValueError", "KeyError", "TypeError", "IndexError", "RuntimeError", "StopIteration",
    "True", "False", "None", "__import__",   # __import__ kept: imports are AST-allowlisted by the parent
]
SAFE_BUILTINS = {n: getattr(_b, n) for n in _SAFE_BUILTIN_NAMES if hasattr(_b, n)}


def _mediated_llm(prompt, **_kw):
    sys.stdout.write("@@LLMREQ@@ " + json.dumps({"prompt": str(prompt)}) + "\n")
    sys.stdout.flush()
    line = sys.stdin.readline()
    if line.startswith("@@LLMRES@@"):
        try:
            return json.loads(line[len("@@LLMRES@@"):].strip()).get("text", "")
        except Exception:
            return ""
    return ""


class Info:  # minimal ADAS-compat namedtuple-ish
    def __init__(self, content, name="", author="", iteration_idx=-1):
        self.content = content; self.name = name; self.author = author; self.iteration_idx = iteration_idx
    def __str__(self):
        return str(self.content)


class LLMAgentBase:  # ADAS-compat, but the call is MEDIATED (no key in child)
    def __init__(self, output_fields, agent_name, role="helpful assistant", **_kw):
        self.output_fields = output_fields; self.agent_name = agent_name; self.role = role
    def __call__(self, input_infos, instruction, **_kw):
        payload = instruction + "\nOUTPUT FIELDS (json keys): " + json.dumps(self.output_fields) \
            + "\nINPUT:\n" + "\n".join(str(i) for i in input_infos)
        txt = _mediated_llm(payload)
        try:
            obj = json.loads(txt)
            vals = [Info(obj.get(f, "")) for f in self.output_fields]
        except Exception:
            vals = [Info(txt) for _ in self.output_fields]
        return vals[0] if len(vals) == 1 else vals


class AgentSystem:
    def __init__(self):
        pass
    def llm(self, prompt):        # simple mediated helper for candidates that prefer it
        return _mediated_llm(prompt)


def main():
    req = json.loads(sys.stdin.readline())
    code, task = req["code"], req.get("task", {})
    g = {"__builtins__": SAFE_BUILTINS, "LLMAgentBase": LLMAgentBase, "Info": Info,
         "AgentSystem": AgentSystem, "json": json}
    exec(compile(code, "<candidate>", "exec"), g)   # code already AST-allowlisted by the parent
    fn = g.get("forward")
    if not callable(fn):
        sys.stdout.write("@@RESULT@@ " + json.dumps({"output": None, "error": "no forward()"}) + "\n")
        return
    AgentSystem.forward = fn
    out = AgentSystem().forward(task)
    if isinstance(out, Info):
        out = out.content
    sys.stdout.write("@@RESULT@@ " + json.dumps({"output": out}, default=str) + "\n")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
