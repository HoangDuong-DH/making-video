"""
runninghub_i2v — SAFE cost-controlled orchestration for AI image-to-video. These tests prove the three
cost-minimisation mechanisms (cache/dedup, budget cap, draft-tier default) + the human-spend gate WITHOUT
ever calling a real API or spending a cent: the HTTP client is INJECTED (a fake counter here).
"""
import os

import pytest

from pixelle_video.services.runninghub_i2v import (
    Budget, TIERS, job_key, estimate_cost, plan_generation, generate_shot,
)


class FakeClient:
    """Stands in for the real RunningHub HTTP client. Counts calls + writes a dummy clip so we can prove
    exactly how many PAID generations happened (each real call would be ~$3)."""
    def __init__(self, out_dir):
        self.calls = 0
        self.out_dir = out_dir

    def __call__(self, *, image, prompt, tier):
        self.calls += 1
        os.makedirs(self.out_dir, exist_ok=True)
        p = os.path.join(self.out_dir, f"clip_{self.calls}.mp4")
        with open(p, "w") as f:
            f.write("fake")
        return {"path": p}


@pytest.fixture
def env(tmp_path):
    out = tmp_path / "clips"
    return {"manifest": str(tmp_path / "manifest.jsonl"), "out_dir": str(out),
            "client": FakeClient(str(out))}


def test_job_key_stable_and_distinct():
    a = job_key("bottle.png", "slow rotation", tier="seedance")
    assert a == job_key("bottle.png", "slow rotation", tier="seedance")   # deterministic
    assert a != job_key("bottle.png", "fast zoom", tier="seedance")        # prompt matters
    assert a != job_key("bottle.png", "slow rotation", tier="kling")       # tier matters


def test_draft_tier_is_default_and_free(env):
    r = generate_shot(image="book.png", prompt="page flip", manifest_path=env["manifest"],
                      out_dir=env["out_dir"], run_client=env["client"])   # no tier, no approval
    assert r["ok"] and r["cost"] == 0.0 and env["client"].calls == 1


def test_paid_tier_refused_without_approval(env):
    r = generate_shot(image="book.png", prompt="cinematic", tier="seedance",
                      manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"])
    assert r["ok"] is False and "approv" in r["reason"].lower()
    assert env["client"].calls == 0 and r["cost"] == 0.0                   # NOT spent


def test_paid_tier_charges_budget_when_approved(env):
    b = Budget(6.0)
    r = generate_shot(image="book.png", prompt="cinematic", tier="seedance", approved=True, budget=b,
                      manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"])
    assert r["ok"] and r["cost"] == 3.0 and env["client"].calls == 1
    assert b.spent() == 3.0 and b.remaining() == 3.0


def test_cache_prevents_respend(env):
    """THE key cost mechanism: an identical (image,prompt,tier) never generates — or pays — twice."""
    b = Budget(6.0)
    kw = dict(image="book.png", prompt="cinematic", tier="seedance", approved=True, budget=b,
              manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"])
    r1 = generate_shot(**kw)
    r2 = generate_shot(**kw)                                               # same job → must hit cache
    assert r1["cached"] is False and r2["cached"] is True
    assert env["client"].calls == 1                                       # generated ONCE, not twice
    assert r2["cost"] == 0.0 and b.spent() == 3.0                          # paid ONCE
    assert r2["path"] == r1["path"]


def test_budget_cap_refuses_over_spend(env):
    b = Budget(2.0)                                                        # < one seedance clip
    r = generate_shot(image="book.png", prompt="cinematic", tier="seedance", approved=True, budget=b,
                      manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"])
    assert r["ok"] is False and "budget" in r["reason"].lower()
    assert env["client"].calls == 0 and b.spent() == 0.0                   # NOT spent


def test_unknown_tier_refused(env):
    r = generate_shot(image="x.png", prompt="p", tier="gpt5video", approved=True,
                      manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"])
    assert r["ok"] is False and env["client"].calls == 0


def test_compliance_gate_blocks_before_spend(env):
    b = Budget(6.0)
    r = generate_shot(image="x.png", prompt="đặc trị nám tận gốc", tier="seedance", approved=True, budget=b,
                      manifest_path=env["manifest"], out_dir=env["out_dir"], run_client=env["client"],
                      compliance=lambda p: {"ok": False, "reason": "medical claim"})
    assert r["ok"] is False and "compliance" in r["reason"].lower()
    assert env["client"].calls == 0 and b.spent() == 0.0


def test_estimate_and_plan_respect_budget():
    assert estimate_cost(3, "seedance") == 9.0
    assert estimate_cost(3, "draft") == 0.0
    shots = ["hero", "macro", "result", "combo", "extra"]
    plan = plan_generation(shots, budget_usd=6.0, tier="seedance")         # only 2 fit in $6
    assert plan["approved"] == ["hero", "macro"] and len(plan["skipped"]) == 3
    assert plan["est_cost"] == 6.0


def test_budget_never_goes_negative():
    b = Budget(3.0)
    b.charge(3.0)
    assert b.remaining() == 0.0 and not b.can_afford(0.5)
