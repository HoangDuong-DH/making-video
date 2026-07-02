"""
run_adas — CLI entry for ADAS offline search (staging only; NOT in any request path).

    python -m adas_domains.koc_authoring.run_adas --domain copy       --n-generation 1 --tasks 2
    python -m adas_domains.koc_authoring.run_adas --domain video_plan --n-generation 1 --tasks 2
    python -m adas_domains.koc_authoring.run_adas --domain video_plan --dry-run     # wire smoke-test, 0 tokens

Safety: key from env ANTHROPIC_API_KEY or keyfile D:\\session\\key.txt ONLY; never printed/persisted. --max-cost
is a hard USD ceiling (pre-call guard). Writes a structured report; winner is NOT deployed — a human decides.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path

from adas_domains.koc_authoring.registry import Registry
from adas_domains.koc_authoring.search import search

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


def _resolve_key():
    k = os.environ.get("ANTHROPIC_API_KEY")
    if k:
        return k
    if _KEYFILE.exists():
        return _KEYFILE.read_text(encoding="utf-8").strip() or None
    return None


# ---------------------------------------------------------------- dry-run fakes (0 tokens), per domain
def _fake_meta_copy(_p):
    return ('THOUGHT: dry stub.\nNAME: dry_copy\nCODE:\n```python\n'
            'def forward(self, taskInfo):\n'
            '    return {"headline": "Lô hội làm sạch dịu nhẹ", '
            '"body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng mỗi ngày.", "cta": "Thêm vào giỏ"}\n```')


def _fake_candidate_copy(_p):
    return ('{"headline": "Lô hội làm sạch dịu nhẹ", '
            '"body": "Nước tẩy trang cấp ẩm, làm sạch nhẹ nhàng cho da mỗi ngày.", "cta": "Thêm vào giỏ"}')


def _fake_meta_vp(_p):
    return ('THOUGHT: dry stub.\nNAME: dry_vp\nCODE:\n```python\n'
            'def forward(self, taskInfo):\n'
            '    import json\n'
            '    raw = self.llm("plan " + str(taskInfo.get("product", "")))\n'
            '    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])\n```')


def _fake_candidate_vp(_p):
    # >=30s (video-min-duration hard gate) + 6 varied shots so the dry-run exercises the REAL gates
    return ('{"theme":"aloe","target_seconds":34,"shots":['
            '{"role":"opening","caption":"Da bạn cần làm sạch dịu nhẹ","seconds":5,"transition_in":"fade_black","asset_ref":"aloe_leaf"},'
            '{"role":"benefit","caption":"Cấp ẩm tức thì cho da","seconds":6,"transition_in":"slide","asset_ref":"aloe_texture"},'
            '{"role":"benefit","caption":"Sạch makeup một lần lau","seconds":6,"transition_in":"dissolve","asset_ref":"aloe_model"},'
            '{"role":"proof","caption":"Chiết xuất lô hội dịu nhẹ","seconds":6,"transition_in":"cut","asset_ref":"aloe_bottle"},'
            '{"role":"trust","caption":"Chính hãng nhập khẩu Châu Âu","seconds":5,"transition_in":"wipe","asset_ref":"aloe_bottle"},'
            '{"role":"cta","caption":"Thêm vào giỏ ngay hôm nay","seconds":6,"transition_in":"fade_black","asset_ref":"aloe_leaf"}],'
            '"cta":{"text":"Thêm vào giỏ ngay"}}')


def _domain(name: str) -> dict:
    if name == "copy":
        from adas_domains.koc_authoring import datasets as ds
        from adas_domains.koc_authoring.prompt import META_SYSTEM
        return {"tasks": ds.TOY_TASKS, "meta_system": META_SYSTEM, "evaluate_fn": None, "init_archive": None,
                "build_prompt": None, "cand_max_tokens": 1200, "fake_meta": _fake_meta_copy,
                "fake_candidate": _fake_candidate_copy, "caveat": ""}
    if name == "video_plan":
        from adas_domains.video_plan_authoring import datasets as ds
        from adas_domains.video_plan_authoring.prompt import META_SYSTEM, build_meta_prompt, get_init_archive
        from adas_domains.video_plan_authoring.evaluator import evaluate_plan
        return {"tasks": ds.TOY_BRIEFS, "meta_system": META_SYSTEM, "evaluate_fn": evaluate_plan,
                "init_archive": get_init_archive, "build_prompt": build_meta_prompt, "cand_max_tokens": 1800,
                "fake_meta": _fake_meta_vp, "fake_candidate": _fake_candidate_vp,
                "caveat": "RENDER-FREE PROXY fitness — it GUIDES search; a human + a REAL render DECIDE. Winner NOT deployed."}
    raise SystemExit(f"unknown --domain {name} (choose: copy | video_plan)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="ADAS offline search (staging only).")
    ap.add_argument("--domain", default="copy", choices=["copy", "video_plan"])
    ap.add_argument("--n-generation", type=int, default=1)
    ap.add_argument("--tasks", type=int, default=2)
    ap.add_argument("--meta-model", default="claude-opus-4-8")
    ap.add_argument("--candidate-model", default="claude-sonnet-4-6")
    ap.add_argument("--max-cost", type=float, default=1.0, help="hard USD ceiling")
    ap.add_argument("--timeout", type=float, default=45.0, help="per-candidate sandbox wall-clock (s)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry-run", action="store_true", help="use fakes, no key, 0 tokens")
    ap.add_argument("--from-store", default=None, metavar="EVAL_JSONL",
                    help="(video_plan) evolve over REAL shipped briefs from an eval_store JSONL "
                         "(written by eval_store.record_outcome after each ship) instead of the toy set")
    ap.add_argument("--min-rating", type=float, default=None,
                    help="(with --from-store) keep only outcomes whose human_rating >= this")
    args = ap.parse_args(argv)
    if args.from_store and args.domain != "video_plan":
        raise SystemExit("--from-store chỉ dùng với --domain video_plan")

    dom = _domain(args.domain)
    tasks = dom["tasks"][: max(1, args.tasks)]
    clock = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
    started = clock()
    stamp = started.replace(":", "").replace("-", "").split(".")[0]
    out_dir = Path(args.out) if args.out else Path(__file__).resolve().parents[2] / "adas_runs" / f"{args.domain}_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = Registry(str(out_dir / "archive.json"), eval_set_version=f"{args.domain}:toy[:{len(tasks)}]", now=clock)
    cost = Cost(budget=args.max_cost)

    if args.dry_run:
        meta_llm, candidate_llm = dom["fake_meta"], dom["fake_candidate"]
        print(f"[dry-run] domain={args.domain} using fakes — no key, 0 tokens")
    else:
        key = _resolve_key()
        if not key and "ANTHROPIC_API_KEY" not in os.environ:
            raise SystemExit("No API key: set ANTHROPIC_API_KEY or create D:\\session\\key.txt (never committed).")
        from adas_domains.koc_authoring.llm_client import make_claude
        meta_raw = make_claude(model=args.meta_model, max_tokens=3200, api_key=key,
                               system=dom["meta_system"], on_usage=cost.add)
        cand_raw = make_claude(model=args.candidate_model, max_tokens=dom["cand_max_tokens"], api_key=key,
                               on_usage=cost.add)
        meta_llm = lambda p: (cost.guard() or meta_raw(p))
        candidate_llm = lambda p: (cost.guard() or cand_raw(p))
        print(f"[live] domain={args.domain} meta={args.meta_model} candidate={args.candidate_model} "
              f"tasks={len(tasks)} n_gen={args.n_generation} max_cost=${args.max_cost}")

    try:
        if args.from_store:
            # ADAS #3: learn from REAL shipped projects (eval_store) instead of the toy briefs
            from adas_domains.video_plan_authoring.evolve import evolve_from_store
            evolve_from_store(args.from_store, meta_llm=meta_llm, candidate_llm=candidate_llm,
                              registry=reg, n_generation=args.n_generation,
                              min_rating=args.min_rating, timeout_s=args.timeout, log=print)
        else:
            search(n_generation=args.n_generation, tasks=tasks, meta_llm=meta_llm, candidate_llm=candidate_llm,
                   registry=reg, timeout_s=args.timeout, log=print,
                   evaluate_fn=dom["evaluate_fn"], init_archive=dom["init_archive"], build_prompt=dom["build_prompt"])
    except RuntimeError as e:
        print(f"[stopped] {e}")

    report = {"run": {"domain": args.domain, "n_generation": args.n_generation, "n_tasks": len(tasks),
                      "meta_model": args.meta_model, "candidate_model": args.candidate_model, "seed": args.seed,
                      "dry_run": args.dry_run, "started_at": started, "finished_at": clock(), **cost.as_dict()},
              "proxy_caveat": dom["caveat"], "summary": reg.summary(),
              "records": reg.records, "rejects": reg.rejects}
    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    s = reg.summary()
    print("\n==================== ADAS RUN REPORT ====================")
    print(f"domain={args.domain}  records={s['n_records']}  rejects={s['n_rejects']}  cost=${cost.usd:.4f}  "
          f"calls={cost.calls}  tokens(in/out)={cost.in_tok}/{cost.out_tok}")
    if dom["caveat"]:
        print(f"CAVEAT: {dom['caveat']}")
    print("leaderboard (by mean fitness):")
    for row in s["leaderboard"]:
        print(f"  {row['mean']!s:>7}  passed_all={row['passed_all']!s:<5}  gen={row['generation']!s:<7}  {row['name']}")
    if s["best"]:
        print(f"BEST: {s['best']['name']} (gen {s['best']['generation']}) "
              f"mean={s['best']['mean_score']} hash={s['best']['code_hash']}")
    print(f"report -> {out_dir / 'report.json'}")
    print("NOTE: winning candidate is NOT deployed. Human reviews the report and decides.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
