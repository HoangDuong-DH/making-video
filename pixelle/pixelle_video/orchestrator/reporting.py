from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from pixelle_video.agents.contracts import AgentPlan, ContextCapsule


BLOCKING_RENDER_GATE_CODES = {
    "CATEGORY_PROFILE_UNKNOWN",
    "CONCEPT_GATE_FAILED",
    "MISSING_REQUIRED_ASSET",
    "PAID_ASSET_APPROVAL_REQUIRED",
    "PAID_ASSET_GENERATION_PENDING",
    "LISTING_VERIFICATION_REQUIRED",
    "AUTHORING_FAILED",
    "AUTHORING_OUTPUT_INVALID",
    "BEATS_RATIONALE_MISSING",
    "PALETTE_PROVENANCE_MISSING",
    "BGM_PROFILE_MISMATCH",
    "CLONE_SUSPECT",
    "ASSET_REFERENCE_INVALID",
    "VOICE_UNVERIFIED",
    "VO_COMPLIANCE_BLOCKED",
    "VO_GENERATION_FAILED",
}


def _plain(value: Any) -> Any:
    if is_dataclass(value):
        return _plain(asdict(value))
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, tuple | list):
        return [_plain(item) for item in value]
    return value


def human_gates_from_capsule(capsule: ContextCapsule) -> list[dict[str, str]]:
    gap = capsule.product_context.get("asset_gap", {})
    gates: list[dict[str, str]] = []
    if capsule.product_context.get("category_profile_error"):
        gates.append(
            {
                "code": "CATEGORY_PROFILE_UNKNOWN",
                "severity": "blocking",
                "message": (
                    "Product category_profile_id is missing or unknown; verify product "
                    "registry before render."
                ),
            }
        )
    for asset_id in gap.get("missing_required_asset_ids", ()):
        gates.append(
            {
                "code": "MISSING_REQUIRED_ASSET",
                "asset_id": str(asset_id),
                "status": "pending",
            }
        )
    for asset_id in gap.get("paid_generatable_asset_ids", ()):
        option = {}
        generation_options = gap.get("generation_options", {})
        if isinstance(generation_options, Mapping):
            option = generation_options.get(asset_id, {}) or {}
        approval = option.get("approval") if isinstance(option, Mapping) else None
        if isinstance(approval, Mapping) and approval.get("status") == "approved":
            gates.append(
                {
                    "code": "PAID_ASSET_GENERATION_PENDING",
                    "asset_id": str(asset_id),
                    "status": "pending",
                }
            )
        elif isinstance(option, Mapping) and option.get("approved_required"):
            gates.append(
                {
                    "code": "PAID_ASSET_APPROVAL_REQUIRED",
                    "asset_id": str(asset_id),
                    "status": "pending",
                }
            )
    listing_context_verified = (
        capsule.product_context.get("listing_context", {}).get("status") == "verified"
    )
    # listing_verified comes from the append-only ledger (verify_listing CLI) via the
    # context builder — human evidence clears the gate without mutating products.index
    ledger_verified = capsule.product_context.get("listing_verified") is True
    if not (listing_context_verified or ledger_verified):
        gates.append(
            {
                "code": "LISTING_VERIFICATION_REQUIRED",
                "status": "pending",
            }
        )
    gates.append({"code": "ADAS_HUMAN_RATING_PENDING", "status": "pending"})
    return gates


def render_allowed(
    capsule: ContextCapsule, human_gates: Sequence[Mapping[str, str]]
) -> bool:
    return not any(
        gate.get("code") in BLOCKING_RENDER_GATE_CODES for gate in human_gates
    )


def write_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_run_report(
    *,
    product_id: str,
    run_id: str,
    run_dir: Path,
    output_path: Path,
    capsule: ContextCapsule,
    agent_plan: AgentPlan,
    human_gates: Sequence[Mapping[str, str]],
    eval_store_path: Path,
    eval_record: Mapping[str, Any],
) -> dict[str, Any]:
    allowed = render_allowed(capsule, human_gates)
    return {
        "schema_version": 1,
        "product_id": product_id,
        "run_id": run_id,
        "status": "ready_to_render" if allowed else "blocked",
        "render_allowed": allowed,
        "paths": {
            "run_dir": str(Path(run_dir).resolve()),
            "output_path": str(Path(output_path).resolve()),
            "eval_store": str(Path(eval_store_path).resolve()),
        },
        "context_capsule": _plain(capsule),
        "agent_plan": _plain(agent_plan),
        "asset_gap": _plain(capsule.product_context.get("asset_gap", {})),
        "human_gates": _plain(list(human_gates)),
        "eval_store_seed": _plain(eval_record),
        "attempts": [],
    }
