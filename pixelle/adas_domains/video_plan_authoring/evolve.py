"""
evolve — ADAS #3 "safe self-evolve": run the SHARED meta-search over the REAL shipped briefs captured in the
eval_store, instead of the toy set. This is the "learn from actual shipped projects" mechanism: pull outcomes
(with their human ratings) → turn them into ADAS tasks → search with the VIDEO-PLAN domain injected.

SAFETY / ISOLATION:
- Offline optimizer, NOT in any request path. NO pixelle_video import (adas_domains must never touch prod runtime).
- This module only READS the store and RUNS search into the given registry. It does NOT auto-apply or deploy any
  winner — promotion stays human-gated in promotion.py.
- An empty store (or an over-strict min_rating that filters everything out) is a NO-OP: the registry is returned
  unchanged with a logged note. It never crashes on "no data".

    evolve_from_store(store_path, *, meta_llm, candidate_llm, registry, n_generation=1,
                      min_rating=None, timeout_s=30.0, log=None) -> registry
"""
from __future__ import annotations

from typing import Callable, Optional

from adas_domains.koc_authoring.search import search
from adas_domains.video_plan_authoring import eval_store
from adas_domains.video_plan_authoring.evaluator import evaluate_plan
from adas_domains.video_plan_authoring.prompt import build_meta_prompt, get_init_archive


def evolve_from_store(store_path, *, meta_llm: Callable, candidate_llm: Optional[Callable], registry,
                      n_generation: int = 1, min_rating: Optional[float] = None,
                      timeout_s: float = 30.0, log: Optional[Callable[[str], None]] = None):
    """Evolve VIDEO-PLAN author agents over REAL shipped briefs from `store_path`.

    Loads outcomes via eval_store.load_eval_set. If `min_rating` is given, keeps only outcomes whose human_rating
    is >= min_rating (learn from the GOOD shipped work); unrated outcomes are dropped in that mode. Converts the
    surviving outcomes to ADAS tasks (eval_store.to_tasks). With no tasks, returns the registry unchanged after a
    logged note (no crash). Otherwise runs the shared search with the VIDEO-PLAN domain injected and returns the
    (mutated) registry.
    """
    log = log or (lambda m: None)

    records = eval_store.load_eval_set(store_path)
    if min_rating is not None:
        records = eval_store.split_by_rating(records, threshold=float(min_rating))["positive"]

    tasks = eval_store.to_tasks(records)
    if not tasks:
        log(f"evolve_from_store: no tasks in store {store_path!s} "
            f"(min_rating={min_rating}); nothing to evolve — registry unchanged.")
        return registry

    log(f"evolve_from_store: {len(tasks)} real brief(s) from {store_path!s} "
        f"(min_rating={min_rating}); running search n_generation={n_generation}.")
    return search(n_generation=n_generation, tasks=tasks, meta_llm=meta_llm, candidate_llm=candidate_llm,
                  registry=registry, timeout_s=timeout_s, log=log,
                  evaluate_fn=evaluate_plan, init_archive=get_init_archive, build_prompt=build_meta_prompt)
