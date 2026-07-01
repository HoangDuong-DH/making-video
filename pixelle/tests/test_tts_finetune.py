"""
ADAS-roadmap #4 — TTS periodic finetune SAFE scaffold. Tests FIRST (TDD).

Pure orchestration/registry/gate for periodic (NOT daily-auto) voice finetuning of the free local
VieNeu-TTS. Consent-gated dataset, versioned checkpoint registry with rollback, eval-gate, and a
human-approved gated-promotion helper. NO torch / audio / network here — metrics are INJECTED.
"""
import inspect
import re

from pixelle_video.services.tts_finetune import (
    record_clip, load_dataset,
    register_checkpoint, current, set_current, rollback,
    is_better, promote_checkpoint,
)


# ----------------------------------------------------------------------------- dataset (consent-gated)
def test_consent_false_not_stored(tmp_path):
    p = str(tmp_path / "ds.jsonl")
    r = record_clip(p, wav_path="a.wav", text="xin chào", speaker="linh", consent=False)
    assert r["stored"] is False and "consent" in r["reason"].lower()
    assert load_dataset(p) == []                       # nothing written


def test_consent_true_stored(tmp_path):
    p = str(tmp_path / "ds.jsonl")
    r = record_clip(p, wav_path="a.wav", text="xin chào", speaker="linh", consent=True, ts="2026-07-01")
    assert r["stored"] is True
    recs = load_dataset(p)
    assert len(recs) == 1
    assert recs[0]["wav_path"] == "a.wav" and recs[0]["text"] == "xin chào"
    assert recs[0]["speaker"] == "linh" and recs[0]["consent"] is True and recs[0]["ts"] == "2026-07-01"


def test_consent_truthy_but_not_true_is_rejected(tmp_path):
    # only the literal True consents — a truthy int/str must NOT be stored (opt-in must be explicit)
    p = str(tmp_path / "ds.jsonl")
    assert record_clip(p, wav_path="a.wav", text="t", speaker="s", consent=1)["stored"] is False
    assert load_dataset(p) == []


def test_dataset_appends(tmp_path):
    p = str(tmp_path / "ds.jsonl")
    record_clip(p, wav_path="a.wav", text="1", speaker="s", consent=True)
    record_clip(p, wav_path="b.wav", text="2", speaker="s", consent=True)
    assert len(load_dataset(p)) == 2


def test_dataset_missing_returns_empty(tmp_path):
    assert load_dataset(str(tmp_path / "nope.jsonl")) == []


def test_dataset_corrupt_line_skipped(tmp_path):
    p = tmp_path / "ds.jsonl"
    record_clip(str(p), wav_path="ok.wav", text="ok", speaker="s", consent=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write("{ not valid json\n")
    recs = load_dataset(str(p))
    assert len(recs) == 1 and recs[0]["wav_path"] == "ok.wav"


# ----------------------------------------------------------------------------- checkpoint registry
def test_register_then_current_none_until_set(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="ckpt-1")
    assert current(p) is None                          # registering does NOT auto-activate


def test_set_current_requires_approval(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="ckpt-1")
    r = set_current(p, "ckpt-1", approved=False)
    assert r["ok"] is False and "approval" in r["reason"].lower()
    assert current(p) is None                          # refusal did not activate

    r2 = set_current(p, "ckpt-1", approved=True)
    assert r2["ok"] is True
    assert current(p) == "ckpt-1"


def test_set_current_truthy_but_not_true_refused(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="ckpt-1")
    assert set_current(p, "ckpt-1", approved=1)["ok"] is False   # only literal True approves
    assert current(p) is None


def test_rollback_reverts_to_previous(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="ckpt-1")
    register_checkpoint(p, checkpoint_id="ckpt-2", parent="ckpt-1")
    set_current(p, "ckpt-1", approved=True)
    set_current(p, "ckpt-2", approved=True)
    assert current(p) == "ckpt-2"

    rolled = rollback(p)
    assert rolled == "ckpt-1"
    assert current(p) == "ckpt-1"                      # reverted to the immediately-previous active


def test_rollback_with_no_history_returns_none(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="ckpt-1")     # never activated -> no active history
    assert rollback(p) is None
    assert current(p) is None


def test_history_preserved_never_lost(tmp_path):
    # rollback must not destroy history; a subsequent rollback keeps behaving sanely
    p = str(tmp_path / "reg.jsonl")
    for cid in ("c1", "c2", "c3"):
        register_checkpoint(p, checkpoint_id=cid)
        set_current(p, cid, approved=True)
    assert current(p) == "c3"
    assert rollback(p) == "c2"
    assert rollback(p) == "c1"


# ----------------------------------------------------------------------------- eval-gate
def test_gate_better_when_lower_wer_and_higher_sim():
    r = is_better({"wer": 0.10, "speaker_sim": 0.90},
                  {"wer": 0.20, "speaker_sim": 0.80})
    assert r["better"] is True
    assert r["deltas"]["wer"] < 0 and r["deltas"]["speaker_sim"] > 0


def test_gate_worse_when_wer_increases():
    r = is_better({"wer": 0.30, "speaker_sim": 0.95},
                  {"wer": 0.20, "speaker_sim": 0.80})
    assert r["better"] is False                          # WER got worse -> fail regardless of sim gain
    assert any("wer" in reason.lower() for reason in r["reasons"])


def test_gate_worse_when_higher_is_better_metric_drops():
    r = is_better({"wer": 0.20, "mos": 3.5},
                  {"wer": 0.20, "mos": 4.0})
    assert r["better"] is False                          # mos dropped


def test_gate_missing_metric_ignored_not_failure():
    # baseline has no speaker_sim; candidate improves wer -> still better (missing is ignored)
    r = is_better({"wer": 0.10, "speaker_sim": 0.99},
                  {"wer": 0.20})
    assert r["better"] is True


def test_gate_equal_metrics_is_better_true():
    # nothing got worse -> passes the gate
    r = is_better({"wer": 0.20, "mos": 4.0}, {"wer": 0.20, "mos": 4.0})
    assert r["better"] is True


# ----------------------------------------------------------------------------- gated promotion
def test_promote_refused_when_not_approved(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="cand")
    r = promote_checkpoint(p, "cand", {"wer": 0.10}, {"wer": 0.20}, approved=False)
    assert r["ok"] is False and "approval" in r["reason"].lower()
    assert current(p) is None


def test_promote_refused_when_not_better_even_if_approved(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="cand")
    r = promote_checkpoint(p, "cand", {"wer": 0.30}, {"wer": 0.20}, approved=True)
    assert r["ok"] is False and "better" in r["reason"].lower()
    assert current(p) is None                            # eval-gate blocked it


def test_promote_succeeds_when_better_and_approved(tmp_path):
    p = str(tmp_path / "reg.jsonl")
    register_checkpoint(p, checkpoint_id="base")
    register_checkpoint(p, checkpoint_id="cand", parent="base")
    set_current(p, "base", approved=True)
    r = promote_checkpoint(p, "cand", {"wer": 0.10, "speaker_sim": 0.9},
                           {"wer": 0.20, "speaker_sim": 0.8}, approved=True)
    assert r["ok"] is True
    assert current(p) == "cand"
    assert rollback(p) == "base"                         # promotion kept rollback path intact


# ----------------------------------------------------------------------------- SAFE invariants
def test_no_heavy_or_network_imports():
    import pixelle_video.services.tts_finetune as m
    src = inspect.getsource(m)
    for banned in ("torch", "soundfile", "librosa", "requests", "urllib.request",
                   "http.client", "socket", "subprocess"):
        assert not re.search(rf"^\s*(import|from)\s+{re.escape(banned)}\b", src, re.M), \
            f"SAFE scaffold must not import {banned}"


def test_docstring_declares_not_daily_auto():
    import pixelle_video.services.tts_finetune as m
    assert m.__doc__ and "not daily" in m.__doc__.lower().replace("-", " ")
