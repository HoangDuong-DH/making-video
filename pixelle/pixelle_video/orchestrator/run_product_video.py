from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Sequence

from pixelle_video.agents.router import route_agents
from pixelle_video.indexing.project_index import find_repo_root
from pixelle_video.orchestrator.concept import build_concept_artifact
from pixelle_video.orchestrator.context import build_product_context_capsule
from pixelle_video.orchestrator.eval_seed import seed_eval_store
from pixelle_video.orchestrator.product_authoring import (
    author_product_native_data,
    register_brain_data,
)
from pixelle_video.orchestrator.reporting import (
    build_run_report,
    human_gates_from_capsule,
    render_allowed,
    write_json,
)
from pixelle_video.orchestrator.render_runner import run_render_attempts
from pixelle_video.orchestrator.run_state import ensure_run_dir, make_run_id
from pixelle_video.orchestrator.vo_pipeline import process_voiceover


def _default_eval_store(root: Path) -> Path:
    return root / "pixelle" / "runs" / "eval_store.jsonl"


def _category_profile(product_context: dict) -> dict:
    profile = product_context.get("category_profile")
    return dict(profile) if isinstance(profile, dict) else {}


def _accepted_render_path(attempts: list[dict]) -> str:
    for attempt in attempts:
        if attempt.get("status") == "accepted" and attempt.get("render_path"):
            return str(attempt["render_path"])
    return ""


def _concept_gate(concept: dict) -> dict[str, str] | None:
    taste_gate = concept.get("taste_gate", {})
    if not isinstance(taste_gate, dict) or taste_gate.get("status") != "failed":
        return None
    return {
        "code": "CONCEPT_GATE_FAILED",
        "severity": "blocking",
        "message": "Concept gate failed; fix product-grounded concept before render.",
    }


def run_product_video(
    product_id: str,
    output_path: Path,
    *,
    root: Path | None = None,
    run_id: str | None = None,
    allow_render: bool = False,
    allow_llm: bool = False,
    reauthor: bool = False,
    eval_store_path: Path | None = None,
    editor_finalize=None,
    native_author=None,
    vo_worker=None,
    vo_list_voices=None,
    register_authoring_cache: bool = True,
) -> dict:
    root = Path(root) if root else find_repo_root()
    run_id = run_id or make_run_id()
    run_dir = ensure_run_dir(root, product_id, run_id)
    output_path = Path(output_path)
    eval_store_path = Path(eval_store_path) if eval_store_path else _default_eval_store(root)

    capsule = build_product_context_capsule(root, product_id)
    concept = build_concept_artifact(capsule)
    authoring = author_product_native_data(
        root=root,
        product_id=product_id,
        capsule=capsule,
        concept=concept,
        run_dir=run_dir,
        allow_llm=allow_llm,
        reauthor=reauthor,
        llm_complete=native_author,
        register_cache=False,
    )
    native_data = authoring.get("native_data")
    voiceover = {
        "status": "skipped",
        "manifest": {"status": "skipped", "lines": []},
        "human_gates": [],
    }
    if isinstance(native_data, dict):
        voiceover = process_voiceover(
            root=root,
            product_id=product_id,
            native_data=native_data,
            category_profile=_category_profile(dict(capsule.product_context)),
            run_dir=run_dir,
            list_voices=vo_list_voices,
            worker=vo_worker,
        )
        native_data = voiceover.get("native_data", native_data)
        native_data_path = run_dir / "native_data.json"
        write_json(native_data_path, native_data)
        if register_authoring_cache and not authoring.get("human_gates") and not voiceover.get("human_gates"):
            authoring["cache_registered"] = register_brain_data(root, product_id, native_data_path)
            authoring["native_data_path"] = str(native_data_path.resolve())
        product_context_with_native = dict(capsule.product_context)
        product_context_with_native["native_data"] = native_data
        product_context_with_native["native_data_source"] = authoring.get("status")
        capsule = replace(capsule, product_context=product_context_with_native)
    agent_plan = route_agents(capsule)
    gates = human_gates_from_capsule(capsule)
    gates.extend(authoring.get("human_gates", []))
    gates.extend(voiceover.get("human_gates", []))
    concept_gate = _concept_gate(concept)
    if concept_gate:
        gates.append(concept_gate)
    allowed_to_render = render_allowed(capsule, gates)
    render_status, attempts = run_render_attempts(
        capsule=capsule,
        output_path=output_path,
        human_gates=gates,
        allow_render=allow_render,
        allow_llm=allow_llm,
        editor_finalize=editor_finalize,
    )
    product_context = dict(capsule.product_context)

    eval_record = seed_eval_store(
        eval_store_path,
        product_id=product_id,
        run_id=run_id,
        report_brief={
            "display_name": product_context.get("display_name"),
            "category_profile_id": product_context.get("category_profile_id"),
            "category_profile": _category_profile(product_context),
            "listing_visual_identity": product_context.get("listing_visual_identity", {}),
            "quality_bar": dict(capsule.quality_bar),
            "asset_gap": product_context.get("asset_gap", {}),
            "concept": concept,
            "authoring": {
                "status": authoring.get("status"),
                "native_data_path": authoring.get("native_data_path", ""),
                "cache_registered": authoring.get("cache_registered", False),
                "human_gates": list(authoring.get("human_gates", [])),
            },
            "voiceover": {
                "status": voiceover.get("status"),
                "human_gates": list(voiceover.get("human_gates", [])),
                "lines": list(voiceover.get("manifest", {}).get("lines", [])),
            },
            "render_allowed": allowed_to_render,
            "status": render_status,
            "human_gates": list(gates),
            "attempt_findings": [
                attempt.get("finding_code")
                for attempt in attempts
                if attempt.get("finding_code")
            ],
        },
        report_plan={
            "agent_plan": {
                "task_intent": agent_plan.task_intent,
                "steps": [step.name for step in agent_plan.steps],
                "risks": list(agent_plan.risks),
            },
            "allow_render_requested": allow_render,
            "allow_llm_requested": allow_llm,
            "reauthor_requested": reauthor,
            "render_status": render_status,
        },
        render_path=_accepted_render_path(attempts),
    )
    report = build_run_report(
        product_id=product_id,
        run_id=run_id,
        run_dir=run_dir,
        output_path=output_path,
        capsule=capsule,
        agent_plan=agent_plan,
        human_gates=gates,
        eval_store_path=eval_store_path,
        eval_record=eval_record,
    )
    report["status"] = render_status
    report["concept"] = concept
    report["authoring"] = {
        "status": authoring.get("status"),
        "native_data_path": authoring.get("native_data_path", ""),
        "cache_registered": authoring.get("cache_registered", False),
        "human_gates": list(authoring.get("human_gates", [])),
    }
    report["voiceover"] = {
        "status": voiceover.get("status"),
        "human_gates": list(voiceover.get("human_gates", [])),
        "manifest": voiceover.get("manifest", {"status": "skipped", "lines": []}),
    }
    report["attempts"] = attempts
    report["render"] = {
        "status": render_status,
        "allowed": allowed_to_render,
    }

    write_json(run_dir / "context_capsule.json", report["context_capsule"])
    write_json(run_dir / "concept.json", concept)
    write_json(run_dir / "product_brief.json", authoring["product_brief"])
    write_json(run_dir / "routing_decision.json", report["agent_plan"])
    write_json(run_dir / "asset_gap.json", report["asset_gap"])
    write_json(run_dir / "human_gates.json", {"human_gates": report["human_gates"]})
    write_json(run_dir / "authoring.json", report["authoring"])
    write_json(run_dir / "vo_manifest.json", report["voiceover"]["manifest"])
    write_json(run_dir / "report.json", report)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Run an E2E product-video orchestration dry-run.")
    parser.add_argument("--product", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--eval-store")
    parser.add_argument("--allow-render", action="store_true")
    parser.add_argument("--allow-llm", action="store_true")
    parser.add_argument("--reauthor", action="store_true")
    args = parser.parse_args(argv)

    report = run_product_video(
        args.product,
        Path(args.out),
        run_id=args.run_id,
        allow_render=args.allow_render,
        allow_llm=args.allow_llm,
        reauthor=args.reauthor,
        eval_store_path=Path(args.eval_store) if args.eval_store else None,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
