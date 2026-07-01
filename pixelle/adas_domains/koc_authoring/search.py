"""
search — the ADAS meta-search loop for the COPY domain (offline optimizer, NOT in the request path).

Per generation:  meta_llm designs a candidate  ->  static_validation (reject unsafe)  ->  run each toy task in
the SANDBOX with a mediated candidate_llm  ->  evaluator scores each output (fail-closed compliance)  ->
bootstrap_ci  ->  structured record archived. LLMs are INJECTED so a deterministic fake drives the tests
(0 tokens, real subprocess sandbox + real evaluator) and real Claude drives production.

    evaluate_candidate(code, tasks, candidate_llm, ...) -> {fitness, per_task, passed_all, mean_score, n_tasks}
    search(*, n_generation, tasks, meta_llm, candidate_llm, registry, ...) -> registry
"""
from __future__ import annotations

import hashlib
import time
from typing import Callable, Optional

from adas_domains.koc_authoring.evaluator import evaluate_output, bootstrap_ci
from adas_domains.koc_authoring.prompt import get_init_archive, build_meta_prompt, parse_candidate
from adas_domains.koc_authoring.sandbox import run_candidate
from adas_domains.koc_authoring.static_validation import validate_code


def _sha(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8")).hexdigest()[:16]


def evaluate_candidate(code: str, tasks: list, candidate_llm: Optional[Callable], *,
                       timeout_s: float = 30.0, max_llm_calls: int = 6,
                       cost_per_call: float = 0.0, evaluate_fn: Optional[Callable] = None) -> dict:
    """Run a candidate over every task in the sandbox and aggregate a STRUCTURED fitness. Never raises.
    `evaluate_fn(output, task, *, cost_usd, latency_s) -> dict` defaults to the COPY-domain evaluator; the
    VIDEO-PLAN domain injects its own — the loop is otherwise identical for every domain."""
    evaluate_fn = evaluate_fn or evaluate_output
    per_task, scores = [], []
    for task in tasks:
        t0 = time.time()
        sb = run_candidate(code, task, timeout_s=timeout_s, llm=candidate_llm, max_llm_calls=max_llm_calls)
        lat = round(time.time() - t0, 3)
        if not sb.get("ok"):
            per_task.append({"product": task.get("product", ""), "passed": False, "score": 0.0,
                             "stage": sb.get("stage"), "fail_reasons": sb.get("reasons", []),
                             "latency_s": lat, "code_hash": sb.get("code_hash")})
            scores.append(0.0)
            continue
        ev = evaluate_fn(sb["output"], task, cost_usd=cost_per_call, latency_s=lat)
        per_task.append({"product": task.get("product", ""), "output": sb["output"],
                         "stage": "ok", **ev})
        scores.append(ev["score"])
    ci = bootstrap_ci(scores)
    passed_all = len(per_task) > 0 and all(p.get("passed") for p in per_task)
    return {"fitness": ci, "per_task": per_task, "passed_all": passed_all,
            "mean_score": ci["mean"], "n_tasks": len(tasks)}


def _record(cand: dict, generation, r: dict, *, prompt: Optional[str] = None) -> dict:
    rec = {"name": cand.get("name", "candidate"), "thought": cand.get("thought", ""),
           "code": cand.get("code", ""), "generation": generation,
           "fitness": r["fitness"], "per_task": r["per_task"], "passed_all": r["passed_all"],
           "mean_score": r["mean_score"], "n_tasks": r["n_tasks"], "code_hash": _sha(cand.get("code", ""))}
    if prompt is not None:
        rec["prompt"] = prompt
    return rec


def search(*, n_generation: int, tasks: list, meta_llm: Callable, candidate_llm: Optional[Callable],
           registry, timeout_s: float = 30.0, cost_per_call: float = 0.0,
           log: Optional[Callable[[str], None]] = None, seed_archive: bool = True,
           evaluate_fn: Optional[Callable] = None, init_archive: Optional[Callable] = None,
           build_prompt: Optional[Callable] = None, parse_fn: Optional[Callable] = None):
    """Run the meta-search. `meta_llm(prompt)->str` designs candidates; `candidate_llm(prompt)->str` is the
    mediated LLM the sandboxed candidate calls. The domain is injected via evaluate_fn / init_archive /
    build_prompt / parse_fn (all default to the COPY domain). Returns the (mutated) registry."""
    log = log or (lambda m: None)
    init_archive = init_archive or get_init_archive
    build_prompt = build_prompt or build_meta_prompt
    parse_fn = parse_fn or parse_candidate

    if seed_archive:
        for cand in init_archive():
            r = evaluate_candidate(cand["code"], tasks, candidate_llm,
                                   timeout_s=timeout_s, cost_per_call=cost_per_call, evaluate_fn=evaluate_fn)
            registry.add(_record(cand, "initial", r))
            log(f"[init] {cand['name']}: mean={r['mean_score']} passed_all={r['passed_all']}")

    for gen in range(1, n_generation + 1):
        prompt = build_prompt(registry.records)
        try:
            raw = meta_llm(prompt)
        except Exception as e:
            registry.log_reject(f"meta_llm error: {e}", gen)
            log(f"[gen {gen}] REJECT meta_llm error: {e}")
            continue
        cand = parse_fn(raw)
        if cand is None:
            registry.log_reject("meta output unparseable", gen, raw_tail=(raw or "")[-300:])
            log(f"[gen {gen}] REJECT unparseable meta output")
            continue
        v = validate_code(cand["code"])
        if not v["ok"]:
            registry.log_reject("static: " + "; ".join(v["reasons"]), gen, name=cand.get("name", ""))
            log(f"[gen {gen}] REJECT static: {cand.get('name','')} -> {v['reasons']}")
            continue
        r = evaluate_candidate(cand["code"], tasks, candidate_llm,
                               timeout_s=timeout_s, cost_per_call=cost_per_call, evaluate_fn=evaluate_fn)
        registry.add(_record(cand, gen, r, prompt=prompt))
        log(f"[gen {gen}] {cand['name']}: mean={r['mean_score']} passed_all={r['passed_all']}")

    return registry
