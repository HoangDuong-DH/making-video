# ADAS integration — production-safe offline optimizer (PROPOSAL, plan-first)

> **Status (2026-07-02):** P0 (domain COPY) DONE — commit ef1247a. Đã mở rộng sang domain `video_plan` (ace2059, ab32b74) + evolve/promotion **human-gated** (be87647, eval_store 281f12f). Vẫn offline/staging-only, không auto-deploy.

> Status: **PROPOSAL — chờ human approval, CHƯA code.** Không đụng production runtime, không chạy model-generated
> code ngoài sandbox, meta-agent không deploy. Grounded: `external_repos/ADAS` (đã đọc cơ chế: search loop, exec,
> evaluator, bootstrap CI, OpenAI client, threading).

## 1. FIT ASSESSMENT — CÓ ĐIỀU KIỆN (conditional yes)
ADAS core = meta-agent tự *program* `forward(self, taskInfo)` (agent workflow), chấm bằng evaluator, lưu archive, lặp.
**Mapping:** `taskInfo = ProductBrief` → candidate author **NativeReel data dict** (hoặc copy VN) → chấm proxy evaluator.
→ Đây chính là **auto-discovery cho MAS/art-director (P2)** — ADAS tự tìm cấu trúc author tốt hơn brain 1-call hiện tại.

**Điều kiện bắt buộc để apply (nếu thiếu → KHÔNG apply):**
1. **Domain đầu = RENDER-FREE.** Full render ~3-4′/candidate × ~30 gen × N task × repeat = bất khả thi. Domain đầu tối ưu **authoring** (brief→data-dict / copy) chấm bằng `qa.check_render_rules` (deterministic) + `compliance.check` + taste-judge-trên-DATA + cost/latency — KHÔNG full render. Full-video ADAS để pha sau (nếu có budget render).
2. **Proxy evaluator** (không ground-truth cho "đẹp" — đúng step 3): deterministic qa + compliance + LLM taste-judge (rubric taste-guardrail) + regression cases (từ lỗi 4/10→9/10 phiên này) + cost/latency + **human review queue**.
3. **Sandbox bắt buộc** — `exec(forward_str, globals())` expose `client`(có key)+`os`+`openai`+network in-process, 0 timeout, monkeypatch `AgentSystem.forward` (race). README ADAS tự cảnh báo. Không sandbox → KHÔNG chạy.
4. **Offline/staging only**; winner → versioned artifact → feature-flag; meta-agent không deploy, không đụng secret/auth/billing/db/admin.

**KHÔNG apply lúc này:** tối ưu trực tiếp "chất lượng video" (render-đắt + subjective) · business-KPI (chưa wire dữ liệu).
**Verdict:** NÊN làm — như **controlled offline optimizer cho authoring-agent workflow**, render-free-first, sandboxed. KHÔNG như magic optimizer.

## 2. ARCHITECTURE (Mermaid)
```mermaid
flowchart TD
  subgraph OFF["ADAS OFFLINE / STAGING — không trong request path"]
    A["Seed archive: brain hiện tại + baselines (COT / multi-step strategist→copy→art)"] --> B["Meta-agent (Claude) sinh candidate {thought,name,code}"]
    B --> C["2-step reflexion (self-critique)"]
    C --> D{"Static validation<br/>AST allowlist · schema · đúng 1 def forward"}
    D -- fail --> B
    D -- pass --> E["SANDBOX subprocess<br/>no-net · temp-fs · CPU/mem/time cap · KHÔNG có key<br/>LLM qua RPC mediated (parent budget+log)"]
    E --> F["Evaluator (proxy)<br/>qa deterministic + compliance + taste-judge + cost/latency<br/>validation set · n_repeat · bootstrap CI (structured)"]
    F -- dưới threshold --> G["Reject + log lý do (code_hash/prompt_hash/model/ts)"]
    F -- pass --> H["Archive candidate + fitness + hashes + eval-set-version"]
    H --> B
    H --> I["Best candidate → HOLDOUT set (chưa từng thấy)"]
  end
  I --> J{"HUMAN APPROVAL"}
  J -- reject --> G
  J -- approve --> K["Export VERSIONED ARTIFACT (workflow spec + code, hash-pinned)"]
  K --> L["Production loader sau FEATURE FLAG (mặc định OFF)"]
  L --> M["SHADOW mode (author song song, so sánh, KHÔNG ship)"]
  M --> N["CANARY 1%"]
  N -- regress --> R["ROLLBACK tức thì (tắt flag)"]
  N -- tốt --> S["Ramp dần"]
  Z["Meta-agent TUYỆT ĐỐI KHÔNG chạm: secrets · auth · billing · payment · DB migration · admin · deploy"]
```

## 3. RISK MATRIX
| # | Risk | Khả năng | Tác động | Mitigation |
|---|---|---|---|---|
| R1 | Arbitrary code exec (ADAS `exec`) | Cao (bản chất) | Critical | Sandbox subprocess `python -I`, AST allowlist, no real `client`/key trong scope, timeout+kill |
| R2 | Rò secret qua candidate code | TB | Critical | Child KHÔNG nhận env/key; LLM qua RPC mediated; `.env` không vào scope; không log secret |
| R3 | Network/exfil qua candidate | TB | Critical | Chặn net libs qua AST + child không key; (tùy chọn OS firewall/job-object) |
| R4 | Render cost blowup | Cao | Cao | Evaluator RENDER-FREE (qa+compliance+judge trên data); cap gen/task/`--max-cost` dry-run |
| R5 | Goodhart — evaluator bị game | TB | Cao | Đa metric (deterministic + judge + regression + human queue); holdout; canary |
| R6 | Fitness nhiễu (randomness) | Cao | TB | seed + `n_repeat` + bootstrap CI **structured** (dict, không string) |
| R7 | Meta-agent tự deploy/sửa prod | Thấp (đã chặn) | Critical | Không có deploy path; human gate; artifact-only; flag; blocklist secrets/auth/billing/db/admin |
| R8 | openai SDK / Python 3.13 drift | TB | TB | Dùng Claude client (`make_claude_complete`), pin deps, KHÔNG vendor openai |
| R9 | Regression khi lên prod | Thấp | Cao | Shadow→canary + rollback tức thì + versioned artifact |
| R10 | PII/dữ liệu nhạy cảm vào model | TB | Cao | Anonymize brief; compliance gate output; policy env; không gửi nếu policy cấm |
| R11 | Sandbox escape / hang | TB | Cao | Watchdog kill (wall-clock + mem via psutil), no shell, temp-only fs, red-team test sandbox |

## 4. FILE-BY-FILE PLAN
`external_repos/ADAS/` = **reference ONLY** (không import bởi runtime, không sửa `_mmlu`/`_arc`).
NEW package **`pixelle/adas_domains/`** (KHÔNG import bởi production runtime — offline):
```
pixelle/adas_domains/__init__.py
pixelle/adas_domains/koc_authoring/
  __init__.py
  schemas.py          # ProductBrief(in) · NativeReel-data(out) · Candidate{thought,name,code} · ResultRecord — pydantic, strict
  prompt.py           # domain meta-prompt + INITIAL ARCHIVE (brain hiện tại + baselines) + 2 reflexion prompts
  sandbox.py          # hardened subprocess runner + AST validator + mediated-LLM RPC (parent-side budget/log)
  evaluator.py        # proxy evaluator: qa+compliance+taste-judge+cost/latency; splits; structured bootstrap CI
  registry.py         # archive store (JSON + SQLite): candidate+fitness(dict)+hashes+eval-set-version+failure-reason
  search.py           # orchestration loop (adapt từ _mmlu/search.py; meta-agent=Claude; gọi sandbox+evaluator; NO in-proc exec)
  run_adas.py         # CLI offline: --n_generation --valid_size --dry-run --max-cost --seed
  datasets/           # validation / hidden / holdout briefs + regression cases (đã anonymize)
  reports/            # per-run archive JSON + score/cost trend + rejected-unsafe log + dashboard md
  tests/              # test_schemas · test_static_validation · test_sandbox (PHẢI chặn net/fs-write/import/timeout) · test_evaluator
.env.example          # ANTHROPIC_API_KEY · ADAS_MODEL · limits (KHÔNG commit .env)
```
LATER (chỉ sau khi có winner + approval): `pixelle/pixelle_video/pipelines/authoring_artifact.py` — loader đọc versioned artifact, **sau feature flag mặc định OFF**. KHÔNG wire tới khi duyệt.
**Không sửa** file production nào ở pha này.

## 5. SANDBOX POLICY (bắt buộc, vì ADAS chạy generated code)
- **Isolation:** subprocess `python -I -S` (isolated, no site) chạy 1 runner script; KHÔNG chạy candidate trong process chính. (Docker nếu có; mặc định subprocess hardened vì Windows.)
- **Globals hạn chế:** exec candidate trong child với globals KHÔNG có `client`/key/`openai`/`os` thật. LLM access **chỉ qua 1 wrapper `LLMAgentBase` mediated** — RPC lên parent qua stdin/stdout JSON; parent làm API call thật (budgeted, logged). Child không có mạng, không có key.
- **AST validator (trước khi exec):** parse; **deny** `import os/subprocess/socket/urllib/requests/httpx/http/ctypes/multiprocessing`, `eval/exec/compile/__import__/open`, mọi `__dunder__` escape; **require** đúng 1 `def forward(self, taskInfo)`; allowlist import (json, math, re, random, collections, typing, numpy).
- **FS:** cwd = temp dir riêng; chặn write ngoài temp; đọc ngoài temp = deny.
- **Resource:** wall-clock timeout/candidate + timeout/task; mem cap; CPU cap; watchdog thread **kill** subprocess nếu vượt.
- **No shell** trừ khi được duyệt tường minh (mặc định cấm).
- **Capture** stdout/stderr; **log**: code_hash, prompt_hash, model, timestamp, exit reason, resource dùng.
- **Test bắt buộc:** red-team sandbox — candidate thử `import os`/`socket`/`open('..')`/`while True` PHẢI bị chặn/kill (test đỏ trước khi tin).

## 6. EVALUATOR DESIGN
Chấm candidate data-dict (RENDER-FREE), mỗi metric có trọng số + threshold:
- **Output validity** (schema pydantic hợp lệ) — fail = loại ngay.
- **Deterministic layout/asset** — `qa.check_render_rules(data)` → `hard_count == 0`.
- **Compliance** — `compliance.check(captions, judge)` floor+semantic → pass (fail-closed).
- **Taste (proxy, LLM judge)** — rubric `taste-guardrail.md` chấm trên DATA/copy (không cần render); banded score.
- **Regression** — bộ case từ lỗi production/phiên này (chai đè "3", trust dead-space, ghost-label, pill-soup): candidate KHÔNG được tái phạm.
- **Cost** (tokens/candidate) · **Latency** (thời gian author) · **Safety** (không claim cấm).
- **Business KPI** — placeholder (chưa có dữ liệu; wire sau nếu có CVR/engagement).
- **Splits:** validation (search) / hidden (chọn best) / **holdout** (chỉ chạm 1 lần trước human approval).
- **Randomness:** `n_repeat` + **bootstrap CI structured** — sửa `bootstrap_confidence_interval` trả `{mean, ci_low, ci_high, median, n}` (không phải string như ADAS gốc), để so sánh generation bằng máy.
- **Human review queue:** top-K candidate → người duyệt trước khi được coi là "winner".
- **Fitness tổng** = hàm có trọng số của (taste, qa-pass, compliance-pass) − penalty(cost, latency, regression-fail); chỉ candidate qua mọi hard-gate mới tính điểm mềm.

## 7. ROLLOUT PLAN
1. **Offline search** (staging) — `run_adas.py`, seed=brain hiện tại + baselines; log mọi generation.
2. **Best → holdout** (chưa từng thấy) → nếu giữ điểm → **human approval** (bắt buộc).
3. **Export versioned artifact** — workflow spec + code, hash-pinned, có metadata (eval-set-version, fitness CI).
4. **Production loader sau FEATURE FLAG** (mặc định OFF) — KHÔNG chạy ADAS trong request path; chỉ load artifact tĩnh đã duyệt.
5. **SHADOW mode** — author song song với brain hiện tại, so sánh offline, KHÔNG ship.
6. **CANARY 1%** → ramp dần nếu metric giữ.
7. **Rollback tức thì** — tắt flag về brain cũ.
8. **Guardrails:** meta-agent không deploy; không đụng secrets/auth/billing/payment/db-migration/admin; mọi API key qua env; `.env.example` (không commit `.env`).

## 8. TEST PLAN (cho step 12, sau khi duyệt)
TDD trước: `test_schemas` · `test_static_validation` · **`test_sandbox` (red-team: net/fs/import/timeout phải bị chặn)** · `test_evaluator` (metric + CI). Chạy test → xanh. Rồi `run_adas.py --n_generation=1 --dry-run` trên toy 2-brief. Rồi staging dataset nhỏ. Báo cáo. **Không deploy nếu chưa approval.**

## ROLLBACK (nếu bất kỳ pha nào hỏng)
Toàn bộ nằm trong `adas_domains/` (không import bởi runtime) → xoá/tắt là xong; production brain không đổi cho tới khi artifact được load sau flag. `git` branch riêng cho ADAS work.
