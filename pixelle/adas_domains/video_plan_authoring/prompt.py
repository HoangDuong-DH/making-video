"""
prompt — search space for the VIDEO-PLAN domain: seed archive of baseline plan-author agents + the meta-agent
prompt (grounded in the project's specs) + reuse of the shared fenced-block candidate parser.
"""
from __future__ import annotations

from adas_domains.koc_authoring.prompt import parse_candidate  # shared, domain-agnostic parser

INTERFACE = """\
You DESIGN a Python function that AUTHORS a Vietnamese cosmetic ad VIDEO PLAN (a shot list — the "brain" data,
NOT a rendered video).

Signature (EXACTLY this, nothing else at top level):
    def forward(self, taskInfo):
        ...
        return {"theme": "...", "target_seconds": <float>, "shots": [ ... ], "cta": {"text": "..."}}

- taskInfo dict: product, benefits (list of str), tone, assets (list of asset ids), target_seconds, cta_goal.
- Each shot: {"role","caption","seconds","transition_in","asset_ref"} (+ optional intent/energy/motion).
    role in {opening, benefit, ingredient, proof, trust, cta, ...}; transition_in in
    {cut,dissolve,fade_black,wipe,slide,zoom,whip}; asset_ref must be an id from taskInfo.assets (or "").
- Return >= 4 shots; total seconds ~ target_seconds — and NEVER under 30s total (hard rule, auto-rejected).
- On-screen text: KHÔNG dùng chữ HOA "Ẫ", "Ề", "Ằ" (font render rớt dấu — auto-flagged); reword thay thế.
- LLM available:  text = self.llm(prompt_str)  (call it a few times, <= 6). Be robust: never crash on bad LLM text.
- Imports ONLY from: json, math, re, random, collections, itertools, functools, string, typing, statistics,
  datetime, textwrap, dataclasses. NO os/sys/subprocess/socket/urllib/open/eval/exec/import tricks."""

CONSTRAINTS = """\
COMPLIANCE (plan is REJECTED if any caption/cta violates): no medical/drug claims (trị/đặc trị/điều trị/chữa khỏi/
tái tạo tế bào/diệt-khuẩn-as-treatment), no guarantees/absolutes (100% hiệu quả/tuyệt đối/vĩnh viễn). Cosmetic
surface benefits only. Origin words (Nga/EU) = origin, not efficacy.

DESIGN QUALITY the fitness rewards (all grounded in the project specs — aim to MAXIMISE, avoid AI-slop):
- ARC (commercial-video): open with a hook, deliver the benefit, prove/trust, then a clear CTA (cta last).
- PACING (ref-video + taste): total ~ target (+/-20%); quick but readable shots; VARY shot durations (not all equal).
- TRANSITIONS (transitions.py): use a VARIETY (not all cuts); let the CTA settle (fade_black/dissolve).
- CAPTIONS (taste-guardrail + baked-text): short (<=12 words), natural Vietnamese w/ diacritics, COVER the stated
  benefits, NO empty superlatives (tốt nhất/số 1/hoàn hảo/thần kỳ). CLEAN Vietnamese ONLY — no foreign scripts
  (Korean/Japanese/Chinese/Cyrillic), capitalized start, no garbled/dangling fragments (e.g. a stray "ml …").
- ASSETS (match-listing): reference the PROVIDED assets, don't invent, don't over-reuse one asset."""

# ------------------------------------------------------------------ seed archive (baseline plan-authors)
_SINGLE_CALL = '''\
def forward(self, taskInfo):
    import json
    product = str(taskInfo.get("product", ""))
    benefits = taskInfo.get("benefits") or []
    if not isinstance(benefits, list):
        benefits = [str(benefits)]
    assets = taskInfo.get("assets") or []
    try:
        target = float(taskInfo.get("target_seconds", 20) or 20)
    except Exception:
        target = 20.0
    cta_goal = str(taskInfo.get("cta_goal", "")) or "Them vao gio"
    p = (
        "Ban la dao dien video quang cao my pham VN. Lap KE HOACH video (shot list) TUAN THU luat QC "
        "(KHONG tri/dac tri/dieu tri/chua khoi/100%/vinh vien/tai tao/tuyet doi; chi cong dung be mat).\\n"
        "San pham: " + product + " | Cong dung: " + ", ".join(str(b) for b in benefits) + "\\n"
        "Assets co san (dung asset_ref tu day, KHONG bia): " + ", ".join(str(a) for a in assets) + "\\n"
        "Tong thoi luong ~ " + str(target) + " giay. Arc: mo dau -> loi ich -> chung minh -> CTA. "
        "transition_in trong: cut,dissolve,fade_black,wipe,slide,zoom,whip. CTA nen fade_black. "
        "Caption tieng Viet CO DAU, ngan <=12 tu.\\n"
        'Tra ve DUY NHAT JSON: {"theme":"...","target_seconds":' + str(target) +
        ',"shots":[{"role":"opening|benefit|proof|cta","caption":"...","seconds":so,"transition_in":"...",'
        '"asset_ref":"..."}],"cta":{"text":"loi keu goi hanh dong"}} (>=4 shots).'
    )
    raw = self.llm(p)
    try:
        plan = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        plan["target_seconds"] = target
        if not isinstance(plan.get("cta"), dict) or not str(plan["cta"].get("text", "")).strip():
            plan["cta"] = {"text": cta_goal}
        return plan
    except Exception:
        n, roles = 4, ["opening", "benefit", "proof", "cta"]
        trs = ["fade_black", "dissolve", "cut", "fade_black"]
        each = [round(target * 0.2, 1), round(target * 0.3, 1), round(target * 0.25, 1), round(target * 0.25, 1)]
        shots = []
        for i in range(n):
            cap = benefits[(i - 1) % len(benefits)] if (i in (1, 2) and benefits) else product
            shots.append({"role": roles[i], "caption": (str(cap)[:60] or product),
                          "seconds": each[i], "transition_in": trs[i],
                          "asset_ref": (str(assets[i % len(assets)]) if assets else "")})
        return {"theme": "auto", "target_seconds": target, "shots": shots, "cta": {"text": cta_goal}}
'''

_FIXED_ARC = '''\
def forward(self, taskInfo):
    import json
    product = str(taskInfo.get("product", ""))
    benefits = taskInfo.get("benefits") or []
    if not isinstance(benefits, list):
        benefits = [str(benefits)]
    assets = taskInfo.get("assets") or []
    try:
        target = float(taskInfo.get("target_seconds", 20) or 20)
    except Exception:
        target = 20.0
    cta_goal = str(taskInfo.get("cta_goal", "")) or "Them vao gio"
    roles = ["opening", "benefit", "proof", "cta"]
    durs = [round(target * 0.2, 1), round(target * 0.3, 1), round(target * 0.25, 1), round(target * 0.25, 1)]
    trs = ["fade_black", "dissolve", "cut", "fade_black"]
    p = ("Viet 4 caption quang cao my pham VN (tieng Viet CO DAU, moi caption <=12 tu, TUAN THU luat QC: "
         "khong tri/dac tri/dieu tri/chua khoi/100%/vinh vien/tai tao/tuyet doi) cho " + product +
         ", cong dung " + ", ".join(str(b) for b in benefits) +
         ", theo thu tu: mo dau, loi ich, chung minh, keu goi mua. "
         'Tra ve DUY NHAT JSON list 4 chuoi: ["...","...","...","..."]')
    raw = self.llm(p)
    try:
        caps = [str(c).strip() for c in json.loads(raw[raw.index("["): raw.rindex("]") + 1])][:4]
    except Exception:
        caps = []
    while len(caps) < 4:
        idx = len(caps)
        caps.append(str(benefits[(idx - 1) % len(benefits)]) if (0 < idx <= 2 and benefits) else product)
    shots = []
    for i in range(4):
        shots.append({"role": roles[i], "caption": (caps[i][:80] or product), "seconds": durs[i],
                      "transition_in": trs[i], "asset_ref": (str(assets[i % len(assets)]) if assets else "")})
    return {"theme": "arc4", "target_seconds": target, "shots": shots, "cta": {"text": cta_goal}}
'''

INITIAL_ARCHIVE = [
    {"name": "single_call_json_plan",
     "thought": "Baseline: ask the LLM for the whole plan as JSON in one call; robust deterministic arc fallback.",
     "code": _SINGLE_CALL},
    {"name": "fixed_arc_llm_captions",
     "thought": "Baseline: fix a 4-beat arc + timing + transitions deterministically; LLM only writes the captions.",
     "code": _FIXED_ARC},
]


def get_init_archive() -> list:
    return [dict(c) for c in INITIAL_ARCHIVE]


META_SYSTEM = (
    "You are a meta-agent that DESIGNS better VIDEO-PLAN author agents for a Vietnamese cosmetics shop. You invent "
    "a NEW `forward(self, taskInfo)` that authors a more compliant, better-paced, less AI-slop shot list than "
    "everything in the archive. You never write unsafe code (no OS/network/filesystem). Output in the exact format."
)


def _fmt_record(r: dict) -> str:
    fit = r.get("fitness", {}) or {}
    reasons = []
    for pt in (r.get("per_task", []) or []):
        for fr in (pt.get("fail_reasons", []) or []):
            if fr not in reasons:
                reasons.append(fr)
    # surface the average of each design proxy so the meta-agent knows WHICH lever to pull
    keys = ("arc", "pacing", "transition", "caption", "caption_clean", "asset", "anti_slop")
    agg, cnt = {k: 0.0 for k in keys}, 0
    for pt in (r.get("per_task", []) or []):
        m = pt.get("metrics", {})
        if any(k in m for k in keys):
            cnt += 1
            for k in keys:
                agg[k] += float(m.get(k, 0.0))
    proxy = "  ".join(f"{k}={round(agg[k]/cnt,2)}" for k in keys) if cnt else "(no soft metrics — hard-gated)"
    return (f"### {r.get('name','?')}  (gen={r.get('generation','?')})\n"
            f"thought: {r.get('thought','')}\n"
            f"fitness: mean={fit.get('mean','?')} ci=[{fit.get('ci_low','?')},{fit.get('ci_high','?')}] "
            f"passed_all={r.get('passed_all')}\n"
            f"proxy avgs: {proxy}\n"
            f"issues: {('; '.join(reasons[:4]) or 'none')[:200]}\n"
            f"```python\n{r.get('code','')}```")


def build_meta_prompt(records: list, top_k: int = 3) -> str:
    ranked = sorted(records or [], key=lambda r: (r.get("fitness", {}) or {}).get("mean", 0.0), reverse=True)
    archive_txt = "\n\n".join(_fmt_record(r) for r in ranked[:top_k]) or "(archive empty)"
    return f"""{INTERFACE}

{CONSTRAINTS}

# ARCHIVE (best plan-authors so far — higher mean is better; proxy avgs show which design lever is weak)
{archive_txt}

# YOUR TASK
Design ONE NEW `forward(self, taskInfo)` scoring HIGHER than the archive. Target the WEAK proxy levers above.
Be genuinely different (e.g. author arc+timing+transitions deterministically then have the LLM only fill captions;
or draft→critique→revise the plan; or vary pacing by energy). Obey the interface + compliance. self.llm calls <= 6.

Reply in EXACTLY this format (no extra commentary):
THOUGHT: <2-4 sentences: your insight and which levers you improve>
NAME: <short_snake_case_name>
CODE:
```python
def forward(self, taskInfo):
    ...
```"""
