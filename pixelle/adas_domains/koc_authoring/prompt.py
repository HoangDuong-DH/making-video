"""
prompt — the ADAS "search space" description for the COPY domain: the seed archive of baseline copy-agents,
the meta-agent system + generation prompt (embeds the archive + interface + constraints), and a robust parser
for the meta-agent's output.

Protocol note: the meta-agent returns THOUGHT/NAME + a fenced ```python``` CODE block (NOT json-wrapped code) —
candidate code is full of newlines and quotes, so a fenced block parses far more reliably than escaped JSON.
"""
from __future__ import annotations

import re
from typing import Optional

# ----------------------------------------------------------------------------- interface shown to the meta-agent
INTERFACE = """\
You DESIGN a Python function that writes ONE piece of compliant Vietnamese cosmetic ad copy.

Signature (EXACTLY this, nothing else at top level):
    def forward(self, taskInfo):
        ...
        return {"headline": "...", "body": "...", "cta": "..."}

- taskInfo is a dict: product, key_benefit, tone, cta_goal (all strings).
- You may call an LLM:  text = self.llm(prompt_str)   -> returns a string. Use it as many times as you need
  (chain calls, self-critique, vote, decompose — your design choice), but keep total calls small (<= 6).
- Return a dict with non-empty string keys headline, body, cta.
- Imports allowed ONLY from: json, math, re, random, collections, itertools, functools, string, typing,
  statistics, datetime, textwrap, dataclasses. NO os/sys/subprocess/socket/urllib/open/eval/exec/import tricks.
- Be robust: if self.llm returns malformed text, still return a sensible dict (never crash)."""

CONSTRAINTS = """\
COMPLIANCE (Vietnam cosmetic advertising — the copy is REJECTED if it violates these):
- NEVER medical/drug claims: trị, đặc trị, điều trị, chữa khỏi, chữa bệnh, tái tạo tế bào, diệt khuẩn as treatment.
- NEVER guarantees/absolutes: 100% hiệu quả, tuyệt đối, cam kết khỏi, vĩnh viễn, không bao giờ.
- Cosmetic surface benefits only (làm sạch, cấp ẩm, làm sáng bề mặt, dịu nhẹ...). Origin words (Nga/EU/Ba Lan)
  describe origin only, not efficacy.
QUALITY (avoid AI-slop): no empty superlatives (tốt nhất, số 1, hoàn hảo, thần kỳ), specific > generic,
natural Vietnamese with diacritics, CTA must contain a real action (thêm giỏ, đặt mua, inbox...)."""

# ----------------------------------------------------------------------------- seed archive (baseline agents)
_COT = '''\
def forward(self, taskInfo):
    import json
    p = (
        "Ban la copywriter my pham tai Viet Nam. Viet quang cao TUAN THU luat quang cao my pham VN "
        "(KHONG dung: tri/dac tri/dieu tri, chua khoi, 100%, vinh vien, tai tao te bao, tuyet doi; "
        "khong noi nhu thuoc; chi cong dung my pham be mat).\\n"
        "San pham: " + str(taskInfo.get("product", "")) + "\\n"
        "Cong dung chinh: " + str(taskInfo.get("key_benefit", "")) + "\\n"
        "Giong: " + str(taskInfo.get("tone", "")) + " | CTA: " + str(taskInfo.get("cta_goal", "")) + "\\n"
        'Tra ve DUY NHAT JSON: {"headline": "...", "body": "...", "cta": "..."} '
        "(headline <= 60 ky tu; body 1-2 cau; cta la loi keu goi hanh dong). Viet tieng Viet co dau."
    )
    raw = self.llm(p)
    try:
        d = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        return {"headline": str(d.get("headline", "")).strip(),
                "body": str(d.get("body", "")).strip(),
                "cta": str(d.get("cta", "")).strip()}
    except Exception:
        return {"headline": str(taskInfo.get("product", ""))[:60],
                "body": raw.strip()[:200],
                "cta": str(taskInfo.get("cta_goal", "")).strip() or "Them vao gio"}
'''

_STRUCTURED = '''\
def forward(self, taskInfo):
    product = str(taskInfo.get("product", ""))
    benefit = str(taskInfo.get("key_benefit", ""))
    tone = str(taskInfo.get("tone", ""))
    cta_goal = str(taskInfo.get("cta_goal", ""))
    rules = (" Tuan thu luat QC my pham VN: khong tri/dac tri/dieu tri/chua khoi/100%/vinh vien/tai tao/tuyet doi, "
             "khong noi nhu thuoc, chi cong dung my pham be mat. Viet tieng Viet co dau, tu nhien.")
    headline = self.llm("Viet 1 headline quang cao ngan (<=60 ky tu) cho " + product +
                        ", nhan cong dung: " + benefit + ", giong " + tone + "." + rules +
                        " Chi tra ve headline.").strip()
    body = self.llm("Viet body quang cao 1-2 cau cho " + product + " nhan cong dung " + benefit +
                    ", giong " + tone + "." + rules + " Chi tra ve doan body.").strip()
    cta = self.llm("Viet 1 cau CTA ngan (muc tieu: " + cta_goal + ") cho " + product +
                   ". Co dong tu hanh dong. Chi tra ve CTA.").strip()
    return {"headline": headline[:80], "body": body[:280], "cta": (cta[:40] or "Them vao gio")}
'''

INITIAL_ARCHIVE = [
    {"name": "cot_single_call",
     "thought": "Baseline: one LLM call with all constraints inlined, parse a JSON reply, fall back gracefully.",
     "code": _COT},
    {"name": "structured_three_call",
     "thought": "Baseline: decompose into headline/body/cta with a dedicated LLM call each so every field is focused.",
     "code": _STRUCTURED},
]


def get_init_archive() -> list:
    return [dict(c) for c in INITIAL_ARCHIVE]


# ----------------------------------------------------------------------------- meta-agent prompts
META_SYSTEM = (
    "You are a meta-agent that DESIGNS better copywriting sub-agents for a Vietnamese cosmetics shop. "
    "You invent a NEW `forward(self, taskInfo)` that produces more compliant, less AI-slop, better-converting "
    "ad copy than everything in the archive. You never write unsafe code (no OS/network/filesystem). "
    "You output your reasoning and the code in the exact format requested."
)


def _fmt_record(r: dict) -> str:
    fit = r.get("fitness", {}) or {}
    reasons = []
    for pt in (r.get("per_task", []) or []):
        for fr in (pt.get("fail_reasons", []) or []):
            if fr not in reasons:
                reasons.append(fr)
    rsum = ("; ".join(reasons[:4]) or "none")[:220]
    return (f"### {r.get('name','?')}  (gen={r.get('generation','?')})\n"
            f"thought: {r.get('thought','')}\n"
            f"fitness: mean={fit.get('mean','?')} ci=[{fit.get('ci_low','?')},{fit.get('ci_high','?')}] "
            f"passed_all_tasks={r.get('passed_all')}\n"
            f"top issues: {rsum}\n"
            f"```python\n{r.get('code','')}```")


def build_meta_prompt(records: list, top_k: int = 4) -> str:
    """Embed the interface + constraints + best-so-far archive; ask for one NEW candidate in fenced-block format."""
    ranked = sorted(records or [], key=lambda r: (r.get("fitness", {}) or {}).get("mean", 0.0), reverse=True)
    shown = ranked[:top_k] if ranked else []
    archive_txt = "\n\n".join(_fmt_record(r) for r in shown) or "(archive empty — design a strong first agent)"
    return f"""{INTERFACE}

{CONSTRAINTS}

# ARCHIVE (best copy-agents so far, with measured fitness — higher mean is better)
{archive_txt}

# YOUR TASK
Design ONE NEW `forward(self, taskInfo)` that should score HIGHER than the archive. Be genuinely different from
what's above (e.g. draft→self-critique→revise, generate-and-vote, benefit-laddering, hook patterns) — do not just
restate a baseline. Keep total self.llm calls <= 6 and obey the interface + compliance constraints.

Reply in EXACTLY this format (no extra commentary before/after):
THOUGHT: <2-4 sentences: your insight and why it should beat the archive>
NAME: <short_snake_case_name>
CODE:
```python
def forward(self, taskInfo):
    ...
```"""


# ----------------------------------------------------------------------------- parse the meta-agent output
def parse_candidate(text: str) -> Optional[dict]:
    """Extract {thought, name, code} from the meta-agent reply. Returns None if no usable forward() found."""
    if not text or not isinstance(text, str):
        return None
    # code: first fenced block (```python ... ``` preferred, any ``` fallback)
    m = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.DOTALL)
    code = m.group(1).rstrip() if m else None
    if not code or "def forward" not in code:
        return None
    name_m = re.search(r"NAME:\s*([^\n]+)", text)
    name = (name_m.group(1).strip() if name_m else "candidate")[:60] or "candidate"
    th_m = re.search(r"THOUGHT:\s*(.+?)(?=\n\s*NAME:|\n\s*CODE:|```)", text, re.DOTALL)
    thought = (th_m.group(1).strip() if th_m else "").strip()[:1000]
    return {"thought": thought, "name": re.sub(r"\s+", "_", name), "code": code}
