import json
from pathlib import Path

from pixelle_video.orchestrator.run_product_video import run_product_video


ROOT = Path(__file__).resolve().parents[2]


def _native_with_vo(text: str = "Serum oc sen cap am diu nhe.") -> dict:
    return {
        "brand": "Beauty Visage",
        "bottle": "cut_snail_full.png",
        "bgm": "bgm.mp3",
        "bgm_id": "skincare_soft_trust",
        "theme": {
            "bg": "#f6efe3",
            "ink": "#0c1b33",
            "palette_source": "listing_visual_identity",
        },
        "beats_rationale": "Snail serum softness and product proof shape the pacing.",
        "voiceover_lines": [
            {"id": "vo1", "beat_index": 0, "text": text},
        ],
        "beats": [
            {
                "type": "footageCaption",
                "dur": 30,
                "src": "sn_hero.png",
                "headline": [{"t": "SERUM OC SEN"}],
            }
        ],
    }


def _profile(voice_name: str = "Truc Ly") -> dict:
    return {
        "id": "cosmetics_vn",
        "voice_persona": {
            "default": {
                "voice_name": voice_name,
                "emotion": "cheerful",
            }
        },
    }


def test_voiceover_generates_wavs_fits_duration_and_reuses_cache(tmp_path):
    from pixelle_video.orchestrator.vo_pipeline import process_voiceover

    calls: list[dict] = []

    def fake_worker(job):
        calls.append(job)
        wav_path = Path(job["lines"][0]["wav_path"])
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        wav_path.write_bytes(b"fake wav")
        return {
            "ok": True,
            "lines": [
                {
                    "id": job["lines"][0]["id"],
                    "wav_path": str(wav_path),
                    "duration_s": 1.2,
                    "cps": 14.0,
                }
            ],
        }

    first = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=_native_with_vo(),
        category_profile=_profile(),
        run_dir=tmp_path / "pixelle" / "runs" / "snail_serum" / "vo_run",
        list_voices=lambda: ["Truc Ly", "Ngoc Lan"],
        worker=fake_worker,
    )
    second = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=_native_with_vo(),
        category_profile=_profile(),
        run_dir=tmp_path / "pixelle" / "runs" / "snail_serum" / "vo_run_2",
        list_voices=lambda: ["Truc Ly", "Ngoc Lan"],
        worker=lambda job: (_ for _ in ()).throw(AssertionError("cache missed")),
    )

    assert first["status"] == "generated"
    assert second["status"] == "cached"
    assert len(calls) == 1
    assert first["native_data"]["beats"][0]["vos"][0]["src"].startswith("snail_serum_vo1_")
    assert first["native_data"]["beats"][0]["dur"] == 900
    assert first["manifest"]["lines"][0]["cache_status"] == "generated"
    assert second["manifest"]["lines"][0]["cache_status"] == "cached"


def test_voiceover_blocks_unverified_voice_without_worker(tmp_path):
    from pixelle_video.orchestrator.vo_pipeline import process_voiceover

    result = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=_native_with_vo(),
        category_profile=_profile("Ngoc Lan"),
        run_dir=tmp_path / "run",
        list_voices=lambda: ["Truc Ly"],
        worker=lambda job: (_ for _ in ()).throw(AssertionError("worker should not run")),
    )

    assert result["status"] == "blocked"
    assert result["human_gates"][0]["code"] == "VOICE_UNVERIFIED"


def test_voiceover_pre_lints_compliance_before_generation(tmp_path):
    from pixelle_video.orchestrator.vo_pipeline import process_voiceover

    result = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=_native_with_vo("Kem đặc trị nám vĩnh viễn, hiệu quả 100%"),
        category_profile=_profile(),
        run_dir=tmp_path / "run",
        list_voices=lambda: ["Truc Ly"],
        worker=lambda job: (_ for _ in ()).throw(AssertionError("worker should not run")),
    )

    assert result["status"] == "blocked"
    assert any(gate["code"] == "VO_COMPLIANCE_BLOCKED" for gate in result["human_gates"])


def test_voiceover_worker_failure_becomes_generation_gate(tmp_path):
    from pixelle_video.orchestrator.vo_pipeline import process_voiceover

    result = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=_native_with_vo(),
        category_profile=_profile(),
        run_dir=tmp_path / "run",
        list_voices=lambda: ["Truc Ly"],
        worker=lambda job: {"ok": False, "error": "model failed"},
    )

    assert result["status"] == "blocked"
    assert result["human_gates"][0]["code"] == "VO_GENERATION_FAILED"


def test_orchestrator_writes_vo_manifest_and_updates_native_data(tmp_path, cleanup_run_dir):
    import shutil

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")

    def fake_author(prompt: str) -> str:
        return json.dumps(_native_with_vo(), ensure_ascii=False)

    def fake_worker(job):
        wav_path = Path(job["lines"][0]["wav_path"])
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        wav_path.write_bytes(b"fake wav")
        return {
            "ok": True,
            "lines": [
                {
                    "id": job["lines"][0]["id"],
                    "wav_path": str(wav_path),
                    "duration_s": 1.1,
                    "cps": 13.0,
                }
            ],
        }

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=work_root,
        run_id="vo_orchestrator",
        allow_llm=True,
        native_author=fake_author,
        vo_worker=fake_worker,
        vo_list_voices=lambda: ["Truc Ly"],
        register_authoring_cache=False,
        eval_store_path=tmp_path / "eval.jsonl",
    )

    run_dir = Path(report["paths"]["run_dir"])
    native_data = json.loads((run_dir / "native_data.json").read_text(encoding="utf-8"))

    assert report["voiceover"]["status"] == "generated"
    assert (run_dir / "vo_manifest.json").exists()
    assert native_data["beats"][0]["vos"][0]["src"].endswith(".wav")
    assert native_data["beats"][0]["dur"] >= 900
def test_voiceover_reads_per_beat_lines_when_root_lines_missing(tmp_path):
    from pixelle_video.orchestrator.vo_pipeline import process_voiceover

    native_data = _native_with_vo()
    native_data.pop("voiceover_lines")
    native_data["beats"][0]["voiceover_lines"] = ["Serum oc sen cap am diu nhe."]

    def fake_worker(job):
        wav_path = Path(job["lines"][0]["wav_path"])
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        wav_path.write_bytes(b"fake wav")
        return {
            "ok": True,
            "lines": [
                {
                    "id": job["lines"][0]["id"],
                    "wav_path": str(wav_path),
                    "duration_s": 1.0,
                    "cps": 13.0,
                }
            ],
        }

    result = process_voiceover(
        root=tmp_path,
        product_id="snail_serum",
        native_data=native_data,
        category_profile=_profile(),
        run_dir=tmp_path / "run",
        list_voices=lambda: ["Truc Ly"],
        worker=fake_worker,
    )

    assert result["status"] == "generated"
    assert result["manifest"]["lines"][0]["beat_index"] == 0
