import json
from pathlib import Path

from pixelle_video.orchestrator import approve_paid_asset
from pixelle_video.orchestrator.generate_paid_asset import generate_paid_asset


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _mini_repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    public = root / "openmontage" / "remotion-composer" / "public"
    public.mkdir(parents=True)
    (public / "sn_hero.png").write_bytes(b"fake image")
    _write_json(
        root / "pixelle" / "data" / "products.index.json",
        {
            "schema_version": 1,
            "products": {
                "snail_serum": {
                    "id": "snail_serum",
                    "display_name": "Serum Oc Sen",
                }
            },
        },
    )
    _write_json(
        root / "pixelle" / "data" / "assets.manifest.json",
        {
            "schema_version": 1,
            "assets": {
                "snail_native_koc_footage": {
                    "product_id": "snail_serum",
                    "kind": "native_koc_footage",
                    "path": "",
                    "status": "generatable_paid",
                    "provenance": "needs_capture_or_source_or_paid_i2v",
                    "generation": {
                        "provider": "runninghub_i2v",
                        "source_image": "sn_hero.png",
                        "prompt": "Native KOC skincare serum footage, no medical claims.",
                        "tier": "seedance",
                        "estimated_cost_usd": 3.0,
                        "budget_usd": 3.0,
                        "approved_required": True,
                        "params": {"duration_s": 5, "aspect_ratio": "9:16"},
                    },
                }
            },
        },
    )
    return root


def test_paid_asset_generation_blocks_without_approval(tmp_path: Path):
    root = _mini_repo(tmp_path)
    calls = []

    report = generate_paid_asset(
        root,
        "snail_serum",
        "snail_native_koc_footage",
        run_id="blocked",
        run_client=lambda **kwargs: calls.append(kwargs) or {"path": "never.mp4"},
    )

    assert report["status"] == "blocked"
    assert report["gate"]["code"] == "PAID_ASSET_APPROVAL_REQUIRED"
    assert calls == []


def test_paid_asset_generation_dry_run_does_not_call_provider_after_approval(
    tmp_path: Path,
):
    root = _mini_repo(tmp_path)
    from pixelle_video.indexing.assets import asset_gap_report

    option = asset_gap_report(root, "snail_serum")["generation_options"][
        "snail_native_koc_footage"
    ]
    ledger = tmp_path / "approval.jsonl"
    approve_paid_asset.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=option,
        approved_budget_usd=3.0,
        ledger_path=ledger,
    )
    calls = []

    report = generate_paid_asset(
        root,
        "snail_serum",
        "snail_native_koc_footage",
        run_id="approved",
        ledger_path=ledger,
        execute=False,
        run_client=lambda **kwargs: calls.append(kwargs) or {"path": "never.mp4"},
    )

    assert report["status"] == "approved_ready"
    assert report["approved"] is True
    assert report["estimated_cost_usd"] == 3.0
    assert calls == []


def test_paid_asset_generation_updates_manifest_only_after_real_clip(
    tmp_path: Path,
):
    root = _mini_repo(tmp_path)
    from pixelle_video.indexing.assets import asset_gap_report

    option = asset_gap_report(root, "snail_serum")["generation_options"][
        "snail_native_koc_footage"
    ]
    ledger = tmp_path / "approval.jsonl"
    approve_paid_asset.record_approval(
        "snail_serum",
        "snail_native_koc_footage",
        generation_option=option,
        approved_budget_usd=3.0,
        ledger_path=ledger,
    )

    def fake_client(*, image, prompt, tier):
        clip = root / "openmontage" / "remotion-composer" / "public" / "snail_paid.mp4"
        clip.write_bytes(b"fake mp4")
        return {"path": str(clip)}

    report = generate_paid_asset(
        root,
        "snail_serum",
        "snail_native_koc_footage",
        run_id="generated",
        ledger_path=ledger,
        execute=True,
        run_client=fake_client,
    )
    manifest = json.loads(
        (root / "pixelle" / "data" / "assets.manifest.json").read_text(encoding="utf-8")
    )
    asset = manifest["assets"]["snail_native_koc_footage"]

    assert report["status"] == "generated"
    assert report["result"]["ok"] is True
    assert asset["status"] == "present"
    assert asset["path"] == "openmontage/remotion-composer/public/snail_paid.mp4"
    assert asset["machine_local"] is True
    assert asset["provenance"] == "paid_i2v_generated"
