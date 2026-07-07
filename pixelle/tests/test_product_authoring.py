import json
from pathlib import Path

from pixelle_video.orchestrator.context import build_product_context_capsule
import pixelle_video.orchestrator.run_product_video as run_product_video_module
from pixelle_video.orchestrator.concept import build_concept_artifact
from pixelle_video.orchestrator.run_product_video import run_product_video


ROOT = Path(__file__).resolve().parents[2]


def _authored_native_payload(caption: str = "SERUM OC SEN MEM DA HON") -> dict:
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
        "beats_rationale": "The beats follow the snail serum listing concept and cream/navy/gold visual world.",
        "beats": [
            {
                "type": "footageCaption",
                "dur": 90,
                "src": "sn_hero.png",
                "headline": [{"t": caption}],
            }
        ],
    }


def test_assemble_product_brief_is_grounded_in_current_product_only():
    from pixelle_video.orchestrator.product_authoring import assemble_product_brief

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)

    brief = assemble_product_brief(capsule, concept)
    dumped = json.dumps(brief, ensure_ascii=False)

    assert brief["product_id"] == "snail_serum"
    assert brief["display_name"] == capsule.product_context["display_name"]
    assert brief["category_profile"]["id"] == "cosmetics_vn"
    assert brief["concept"]["angle_name"] == concept["angle_name"]
    assert brief["assets"]["bottle"]["src"] == "cut_snail_full.png"
    assert brief["assets"]["listing_images"][0]["src"] == "sn_hero.png"
    assert brief["assets"]["footage"] == []
    assert brief["assets"]["voiceover_plan"]["status"] == "generatable"
    assert brief["authoring_policy"]["prior_product_examples_allowed"] is False
    assert "latest_outputs" not in dumped
    assert "NativeReel_aloe" not in dumped
    assert "lala" not in dumped.lower()


def test_orchestrator_writes_product_brief_and_native_data_with_injected_author(
    tmp_path, cleanup_run_dir
):
    cleanup_run_dir("authoring_run")

    def fake_author(prompt: str) -> str:
        assert "PRODUCT BRIEF" in prompt
        assert "Serum" in prompt
        assert "cosmetics_vn" in prompt
        assert "bgm_id" in prompt
        assert "palette_source" in prompt
        assert "beats_rationale" in prompt
        assert "cut_snail_full.png" in prompt
        assert "sn_hero.png" in prompt
        assert "eveline_logo" not in prompt
        assert "velvet_logo" not in prompt
        assert "latest_outputs" not in prompt
        return json.dumps(_authored_native_payload(), ensure_ascii=False)

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=ROOT,
        run_id="authoring_run",
        allow_llm=True,
        reauthor=True,
        native_author=fake_author,
        register_authoring_cache=False,
        eval_store_path=tmp_path / "eval.jsonl",
    )

    run_dir = Path(report["paths"]["run_dir"])
    product_brief_path = run_dir / "product_brief.json"
    native_data_path = run_dir / "native_data.json"

    assert product_brief_path.exists()
    assert native_data_path.exists()
    assert report["authoring"]["status"] == "authored"
    assert report["authoring"]["native_data_path"] == str(native_data_path.resolve())
    assert report["context_capsule"]["product_context"]["native_data"]["bgm_id"] == "skincare_soft_trust"
    assert report["status"] == "blocked"


def test_authoring_output_gate_blocks_cross_product_caption_clone(tmp_path):
    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    other_native = _authored_native_payload("A VERY SPECIFIC LONG CAPTION THAT SHOULD NOT CLONE")
    other_path = tmp_path / "pixelle" / "cached" / "other_native.json"
    other_path.parent.mkdir(parents=True)
    other_path.write_text(json.dumps(other_native, ensure_ascii=False), encoding="utf-8")
    products_path = tmp_path / "pixelle" / "data" / "products.index.json"
    products_path.parent.mkdir(parents=True)
    products_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "products": {
                    "snail_serum": {"id": "snail_serum", "brain_data": []},
                    "other_product": {
                        "id": "other_product",
                        "brain_data": [str(other_path.relative_to(tmp_path)).replace("\\", "/")],
                    },
                },
            }
        ),
        encoding="utf-8",
    )

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    gates = validate_native_data(
        tmp_path,
        "snail_serum",
        brief,
        _authored_native_payload("A VERY SPECIFIC LONG CAPTION THAT SHOULD NOT CLONE"),
    )

    assert any(gate["code"] == "CLONE_SUSPECT" for gate in gates)


def test_authoring_output_gate_requires_bgm_id_from_profile():
    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    native_data = _authored_native_payload()
    native_data["bgm_id"] = "generic_bgm"

    gates = validate_native_data(ROOT, "snail_serum", brief, native_data)

    assert any(gate["code"] == "BGM_PROFILE_MISMATCH" for gate in gates)


def test_authoring_output_gate_rejects_asset_paths_not_in_current_manifest():
    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    native_data = _authored_native_payload()
    native_data["bottle"] = "old_product_bottle.png"
    native_data["beats"][0]["src"] = "stock_footage.mp4"

    gates = validate_native_data(ROOT, "snail_serum", brief, native_data)

    assert any(gate["code"] == "ASSET_REFERENCE_INVALID" for gate in gates)


def test_authoring_output_allows_generated_voiceover_wavs_for_same_product(tmp_path):
    import shutil

    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")
    public = work_root / "openmontage" / "remotion-composer" / "public"
    public.mkdir(parents=True)
    for name in ("cut_snail_full.png", "sn_hero.png", "bgm.mp3", "snail_serum_vo1_fake.wav"):
        (public / name).write_bytes(b"fake")

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    native_data = _authored_native_payload()
    native_data["beats"][0]["vos"] = [{"src": "snail_serum_vo1_fake.wav", "offset": 6}]

    gates = validate_native_data(work_root, "snail_serum", brief, native_data)

    assert not [gate for gate in gates if gate["code"] == "ASSET_REFERENCE_INVALID"]


def test_cached_native_data_allows_regeneratable_voiceover_refs_when_wavs_missing(tmp_path):
    import shutil

    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")
    public = work_root / "openmontage" / "remotion-composer" / "public"
    public.mkdir(parents=True)
    for name in ("cut_snail_full.png", "sn_hero.png", "bgm.mp3"):
        (public / name).write_bytes(b"fake")

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    native_data = _authored_native_payload()
    native_data["voiceover_lines"] = [
        {"id": "vo1", "beat_index": 0, "text": "Co the tai sinh voiceover."}
    ]
    native_data["beats"][0]["vos"] = [{"src": "snail_serum_vo1_missing.wav", "offset": 6}]

    gates = validate_native_data(work_root, "snail_serum", brief, native_data)

    assert not [gate for gate in gates if gate["code"] == "ASSET_REFERENCE_INVALID"]
    assert not [gate for gate in gates if gate["code"] == "STATIC_RENDER_RULES_FAILED"]


def test_invalid_authored_output_is_not_registered_to_product_index(tmp_path, cleanup_run_dir):
    import shutil

    from pixelle_video.orchestrator.product_authoring import register_brain_data

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")
    before_products = json.loads((work_root / "pixelle" / "data" / "products.index.json").read_text(encoding="utf-8"))
    before_brain_data = list(before_products["products"]["snail_serum"].get("brain_data", []))
    cleanup_run_dir("invalid_authoring_cache")

    def fake_author(prompt: str) -> str:
        payload = _authored_native_payload()
        payload.pop("beats_rationale")
        return json.dumps(payload, ensure_ascii=False)

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=work_root,
        run_id="invalid_authoring_cache",
        allow_llm=True,
        reauthor=True,
        native_author=fake_author,
        register_authoring_cache=True,
        eval_store_path=tmp_path / "eval.jsonl",
    )

    products = json.loads((work_root / "pixelle" / "data" / "products.index.json").read_text(encoding="utf-8"))

    assert report["authoring"]["status"] == "blocked"
    assert any(gate["code"] == "BEATS_RATIONALE_MISSING" for gate in report["human_gates"])
    assert products["products"]["snail_serum"]["brain_data"] == before_brain_data


def test_register_brain_data_copies_cache_to_tracked_data_dir(tmp_path):
    import shutil

    from pixelle_video.orchestrator.product_authoring import register_brain_data

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")
    products_path = work_root / "pixelle" / "data" / "products.index.json"
    products = json.loads(products_path.read_text(encoding="utf-8"))
    products["products"]["snail_serum"]["brain_data"] = []
    products_path.write_text(json.dumps(products, ensure_ascii=False), encoding="utf-8")
    run_native = work_root / "pixelle" / "runs" / "snail_serum" / "run_a" / "native_data.json"
    run_native.parent.mkdir(parents=True)
    payload = _authored_native_payload("TRACKED CACHE CAPTION")
    run_native.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    registered = register_brain_data(work_root, "snail_serum", run_native)
    products = json.loads((work_root / "pixelle" / "data" / "products.index.json").read_text(encoding="utf-8"))
    cache_path = work_root / "pixelle" / "data" / "brain" / "snail_serum.native_data.json"

    assert registered is True
    assert cache_path.exists()
    assert json.loads(cache_path.read_text(encoding="utf-8"))["beats"][0]["headline"][0]["t"] == "TRACKED CACHE CAPTION"
    assert products["products"]["snail_serum"]["brain_data"] == [
        "pixelle/data/brain/snail_serum.native_data.json"
    ]
def test_authoring_output_gate_rejects_nested_beat_payload_shape():
    from pixelle_video.orchestrator.product_authoring import (
        assemble_product_brief,
        validate_native_data,
    )

    capsule = build_product_context_capsule(ROOT, "snail_serum")
    concept = build_concept_artifact(capsule)
    brief = assemble_product_brief(capsule, concept)
    native_data = _authored_native_payload()
    native_data["beats"][0] = {
        "type": "footageCaption",
        "dur": 90,
        "footageCaption": {
            "src": "sn_hero.png",
            "headline": [{"t": "SERUM OC SEN"}],
        },
    }

    gates = validate_native_data(ROOT, "snail_serum", brief, native_data)

    assert any(gate["code"] == "SCHEMA_SHAPE_INVALID" for gate in gates)


def test_static_render_rules_block_cache_registration_for_missing_bgm(tmp_path, cleanup_run_dir):
    import shutil

    work_root = tmp_path / "repo"
    shutil.copytree(ROOT / "pixelle" / "data", work_root / "pixelle" / "data")
    before_products = json.loads((work_root / "pixelle" / "data" / "products.index.json").read_text(encoding="utf-8"))
    before_brain_data = list(before_products["products"]["snail_serum"].get("brain_data", []))
    bgm_index = json.loads((work_root / "pixelle" / "data" / "bgm.index.json").read_text(encoding="utf-8"))
    bgm_index["bgm"]["skincare_soft_trust"]["file"] = "missing_bgm.mp3"
    (work_root / "pixelle" / "data" / "bgm.index.json").write_text(
        json.dumps(bgm_index, ensure_ascii=False),
        encoding="utf-8",
    )
    cleanup_run_dir("bad_bgm_cache")

    def fake_author(prompt: str) -> str:
        payload = _authored_native_payload()
        payload["bgm_id"] = "skincare_soft_trust"
        payload["bgm"] = "llm_invented_bgm.mp3"
        return json.dumps(payload, ensure_ascii=False)

    report = run_product_video(
        "snail_serum",
        tmp_path / "out.mp4",
        root=work_root,
        run_id="bad_bgm_cache",
        allow_llm=True,
        reauthor=True,
        native_author=fake_author,
        register_authoring_cache=True,
        eval_store_path=tmp_path / "eval.jsonl",
    )

    products = json.loads((work_root / "pixelle" / "data" / "products.index.json").read_text(encoding="utf-8"))

    assert report["authoring"]["status"] == "blocked"
    assert any(gate["code"] == "STATIC_RENDER_RULES_FAILED" for gate in report["human_gates"])
    assert products["products"]["snail_serum"]["brain_data"] == before_brain_data
