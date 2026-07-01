"""
run_adas — CLI entry for the ADAS COPY-domain offline search (staging only; NOT in any request path).

    python -m adas_domains.koc_authoring.run_adas --n-generation 1 --tasks 2
    python -m adas_domains.koc_authoring.run_adas --dry-run          # wire smoke-test, 0 tokens, no key

Safety: reads the API key from env ANTHROPIC_API_KEY or the keyfile D:\\session\\key.txt ONLY; never prints or
persists it. --max-cost is a hard USD ceiling (pre-call guard across meta + candidate). Writes a structured
report; the winning candidate is NOT deployed — a human reviews the report and decides.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path

from adas_domains.koc_authoring.datasets import TOY_TASKS
from adas_domains.koc_authoring.prompt import META_SYSTEM
from adas_domains.koc_authoring.registry import Registry
from adas_domains.koc_authoring.search import search

# per-1M-token USD (from claude-api skill pricing table)
_PRICES = {"claude-opus-4-8": (5.0, 25.0), "claude-opus-4-7": (5.0, 25.0), "claude-opus-4-6": (5.0, 25.0),
           "claude-sonnet-4-6": (3.0, 15.0), "claude-haiku-4-5": (1.0, 5.0), "claude-fable-5": (10.0, 50.0)}
_KEYFILE = Path(r"D:\session\key.txt")


class Cost:
    def __init__(self, budget=None):
        self.usd = 0.0; self.calls = 0; self.in_tok = 0; self.out_tok = 0; self.budget = budget

    def add(self, i: int, o: int, model: str):
        pi, po = _PRICES.get(model, (5.0, 25.0))
        self.usd += i / 1e6 * pi + o / 1e6 * po
        self.in_tok += i; self.out_tok += o; self.calls += 1

    def guard(self):
        if self.budget is not None and self.usd >= self.budget:
            raise RuntimeError(f"--max-cost ${self.budget} reached (spent ${self.usd:.4f})")

    def as_dict(self):
        return {"cost_usd": round(self.usd, 4), "calls": self.calls,
                "input_tokens": self.in_tok, "output_tokens": self.out_tok}


def _resolve_key() -> str | None:
    k = os.environ.get("ANTHROPIC_API_KEY")
    if k:
        return k
    if _KEYFILE.exists():
        return _KEYFILE.read_text(encoding="utf-8").strip() or None
    return None


def _fake_meta(_prompt: str) -> str:
    return ('THOUGHT: dry-run stub.\nNAME: dry_run_stub\nCODE:\n```python\n'
            'def forward(self, taskInfo):\n'
            '    return {"headline": "Lô hội làm sạch dịu nhẹ", '
            '"body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng mỗi ngày.", "cta": "Thêm vào giỏ"}\n```')


def _fake_candidate(_prompt: str) -> str:
    return ('{"headline": "Lô hội làm sạch dịu nhẹ", '
            '"body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng cho da mỗi ngày.", "cta": "Thêm vào giỏ"}')


def main(argv=None):
    ap = argparse.ArgumentParser(description="ADAS COPY-domain offline search (staging only).")
    ap.add_argument("--n-generation", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=2, help="how many TOY_TASKS to evaluate on")
    ap.add_argument("--meta-model", default="claude-opus-4-8")
    ap.add_argument("--candidate-model", default="claude-sonnet-4-6")
    ap.add_argument("--max-cost", type=float, default=1.0, help="hard USD ceiling")
    ap.add_argument("--timeout", type=float, default=45.0, help="per-candidate sandbox wall-clock (s)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None, help="output dir (default: pixelle/adas_runs/<stamp>)")
    ap.add_argument("--dry-run", action="store_true", help="use fakes, no key, 0 tokens")
    args = ap.parse_args(argv)

    tasks = TOY_TASKS[: max(1, args.tasks)]
    clock = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
    started = clock()
    stamp = started.replace(":", "").replace("-", "").split(".")[0]
    out_dir = Path(args.out) if args.out else Path(__file__).resolve().parents[2] / "adas_runs" / f"run_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = Registry(str(out_dir / "archive.json"), eval_set_version=f"toy-v1[:{len(tasks)}]", now=clock)
    cost = Cost(budget=args.max_cost)

    if args.dry_run:
        meta_llm, candidate_llm = _fake_meta, _fake_candidate
        print("[dry-run] using fakes — no API key, 0 tokens")
    else:
        key = _resolve_key()
        if not key and "ANTHROPIC_API_KEY" not in os.environ:
            raise SystemExit("No API key: set ANTHROPIC_API_KEY or create D:\\session\\key.txt (never committed).")
        from adas_domains.koc_authoring.llm_client import make_claude
        meta_raw = make_claude(model=args.meta_model, max_tokens=3000, api_key=key, system=META_SYSTEM,
                               on_usage=cost.add)
        cand_raw = make_claude(model=args.candidate_model, max_tokens=1200, api_key=key, on_usage=cost.add)
        meta_llm = lambda p: (cost.guard() or meta_raw(p))
        candidate_llm = lambda p: (cost.guard() or cand_raw(p))
        print(f"[live] meta={args.meta_model} candidate={args.candidate_model} "
              f"tasks={len(tasks)} n_gen={args.n_generation} max_cost=${args.max_cost}")

    try:
        search(n_generation=args.n_generation, tasks=tasks, meta_llm=meta_llm,
               candidate_llm=candidate_llm, registry=reg, timeout_s=args.timeout, log=print)
    except RuntimeError as e:
        print(f"[stopped] {e}")

    report = {"run": {"n_generation": args.n_generation, "n_tasks": len(tasks),
                      "meta_model": args.meta_model, "candidate_model": args.candidate_model,
                      "seed": args.seed, "dry_run": args.dry_run, "started_at": started,
                      "finished_at": clock(), **cost.as_dict()},
              "summary": reg.summary(), "records": reg.records, "rejects": reg.rejects}
    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    s = reg.summary()
    print("\n==================== ADAS RUN REPORT ====================")
    print(f"records={s['n_records']}  rejects={s['n_rejects']}  cost=${cost.usd:.4f}  "
          f"calls={cost.calls}  tokens(in/out)={cost.in_tok}/{cost.out_tok}")
    print("leaderboard (by mean fitness):")
    for row in s["leaderboard"]:
        print(f"  {row['mean']!s:>7}  passed_all={row['passed_all']!s:<5}  "
              f"gen={row['generation']!s:<7}  {row['name']}")
    if s["best"]:
        print(f"BEST: {s['best']['name']} (gen {s['best']['generation']}) "
              f"mean={s['best']['mean_score']} hash={s['best']['code_hash']}")
    print(f"report -> {out_dir / 'report.json'}")
    print("NOTE: winning candidate is NOT deployed. Human reviews the report and decides.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
