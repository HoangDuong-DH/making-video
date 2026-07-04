from __future__ import annotations

import re
from typing import Any, Mapping

from pixelle_video.agents.contracts import ContextCapsule


REQUIRED_CONCEPT_FIELDS = (
    "listing_read",
    "core_tension",
    "visual_world",
    "proof_source",
    "angle_name",
    "angle_rationale",
)

_TOKEN_RE = re.compile(r"\w+", re.UNICODE)
_LISTING_EVIDENCE_FIELD_NAMES = frozenset(
    {
        "listing_text",
        "compliance_notes",
    }
)
_TOP_LEVEL_STRUCTURAL_FIELD_NAMES = (
    "id",
    "display_name",
    "brand",
    "category",
    "market",
    "origin",
    "category_profile_id",
    "category_profile",
    "listing_visual_identity",
    "asset_gap",
    "quality_bar",
)
_LISTING_METADATA_LABELS = (
    "asset",
    "asset_gap",
    "bar",
    "brand",
    "category",
    "category_profile",
    "category_profile_id",
    "compliance",
    "compliance_domain",
    "concept",
    "concept_requirements",
    "density",
    "display",
    "display_name",
    "domain",
    "energy",
    "gap",
    "id",
    "label",
    "labels",
    "market",
    "metadata",
    "missing",
    "missing_required_asset_ids",
    "motion",
    "motion_energy",
    "origin",
    "palette",
    "profile",
    "quality",
    "quality_bar",
    "required",
    "requirements",
    "shot",
    "shot_variance",
    "tone",
    "typography",
    "variance",
    "visual",
    "visual_density",
    "visual_identity",
)


def _clean_text(value: Any) -> str:
    return " ".join(str(value or "").split())


def _first_non_empty(*values: Any) -> str:
    for value in values:
        text = _clean_text(value)
        if text:
            return text
    return ""


def _excerpt(text: str, *, limit: int = 180) -> str:
    text = _clean_text(text)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _product_marker(product_context: Mapping[str, Any], listing_text: str) -> str:
    return _first_non_empty(
        product_context.get("display_name"),
        product_context.get("id"),
        listing_text,
    )


def _tokens(value: Any) -> tuple[str, ...]:
    return tuple(
        token.casefold()
        for token in _TOKEN_RE.findall(_clean_text(value))
        if len(token) >= 3
    )


def _semantic_tokens(value: Any) -> tuple[str, ...]:
    text = _clean_text(value)
    expanded = re.sub(r"[_\-]+", " ", text)
    return tuple(dict.fromkeys((*_tokens(text), *_tokens(expanded))))


def _structural_tokens_from_value(value: Any) -> set[str]:
    if isinstance(value, Mapping):
        tokens: set[str] = set()
        for key, item in value.items():
            key_text = str(key)
            tokens.update(_semantic_tokens(key_text))
            if key_text in _LISTING_EVIDENCE_FIELD_NAMES:
                continue
            tokens.update(_structural_tokens_from_value(item))
        return tokens
    if isinstance(value, (list, tuple, set)):
        return {
            token
            for item in value
            for token in _structural_tokens_from_value(item)
        }
    return set(_semantic_tokens(value))


def _metadata_tokens(
    product_context: Mapping[str, Any],
    quality_bar: Mapping[str, Any] | None = None,
) -> set[str]:
    metadata_tokens = set(_LISTING_METADATA_LABELS)
    for field_name in _TOP_LEVEL_STRUCTURAL_FIELD_NAMES:
        metadata_tokens.update(_semantic_tokens(field_name))
        if field_name in product_context:
            metadata_tokens.update(
                _structural_tokens_from_value(product_context[field_name])
            )
    if quality_bar:
        metadata_tokens.update(_semantic_tokens("quality_bar"))
        metadata_tokens.update(_structural_tokens_from_value(quality_bar))
    return metadata_tokens


def _listing_detail_tokens(
    product_context: Mapping[str, Any],
    listing_text: str,
    *,
    quality_bar: Mapping[str, Any] | None = None,
) -> tuple[str, ...]:
    metadata = _metadata_tokens(product_context, quality_bar)
    details: list[str] = []
    for token in _tokens(listing_text):
        if token in metadata or token in details:
            continue
        details.append(token)
    return tuple(details)


def _grounding_evidence(
    product_context: Mapping[str, Any],
    listing_text: str,
    *,
    quality_bar: Mapping[str, Any] | None = None,
    limit: int = 6,
) -> str:
    return ", ".join(
        _listing_detail_tokens(
            product_context,
            listing_text,
            quality_bar=quality_bar,
        )[:limit]
    )


def _visual_world(product_context: Mapping[str, Any]) -> str:
    identity = product_context.get("listing_visual_identity", {})
    if not isinstance(identity, Mapping):
        identity = {}
    palette = ", ".join(_clean_text(item) for item in identity.get("palette", ()) if item)
    tone = _clean_text(identity.get("tone"))
    typography = _clean_text(identity.get("typography_notes"))
    parts = []
    if palette:
        parts.append(f"palette {palette}")
    if tone:
        parts.append(f"tone {tone}")
    if typography:
        parts.append(f"type {typography}")
    return "; ".join(parts)


def _proof_source(product_context: Mapping[str, Any]) -> str:
    provenance = product_context.get("provenance", {})
    if not isinstance(provenance, Mapping):
        provenance = {}
    asset_gap = product_context.get("asset_gap", {})
    missing_assets: list[Any] = []
    if isinstance(asset_gap, Mapping):
        missing_assets = list(asset_gap.get("missing_required_asset_ids", ()))
    source_bits = [
        f"listing_text={provenance.get('listing_text', 'available')}",
        f"visual_identity={provenance.get('listing_visual_identity', 'available')}",
        f"missing_required_assets={len(missing_assets)}",
    ]
    return "; ".join(source_bits)


def _anti_template_checks(
    *,
    product_context: Mapping[str, Any],
    concept_text: str,
    listing_read: str,
    angle_rationale: str,
    quality_bar: Mapping[str, Any] | None = None,
) -> dict[str, bool]:
    prior_outputs = tuple(product_context.get("latest_outputs", ()))
    no_prior_project_as_standard = not any(
        _clean_text(output) and _clean_text(output) in concept_text
        for output in prior_outputs
    )
    listing_detail_tokens = _listing_detail_tokens(
        product_context,
        listing_read,
        quality_bar=quality_bar,
    )
    rationale_tokens = set(_tokens(angle_rationale))
    product_grounded = bool(listing_detail_tokens) and any(
        token in rationale_tokens for token in listing_detail_tokens
    )
    return {
        "no_prior_project_as_standard": no_prior_project_as_standard,
        "product_grounded": product_grounded,
    }


def _deterministic_findings(concept: Mapping[str, Any]) -> list[str]:
    findings: list[str] = []
    for field in REQUIRED_CONCEPT_FIELDS:
        if not _clean_text(concept.get(field)):
            findings.append(f"{field} is empty")
    checks = concept.get("anti_template_checks", {})
    if isinstance(checks, Mapping):
        for name, passed in checks.items():
            if passed is not True:
                if name == "product_grounded":
                    findings.append(
                        "product_grounded check failed: listing_read and "
                        "angle_rationale need product-specific listing detail "
                        "beyond product metadata"
                    )
                else:
                    findings.append(f"{name} check failed")
    else:
        findings.append("anti_template_checks is missing")
    return findings


def build_concept_artifact(capsule: ContextCapsule) -> dict[str, Any]:
    product_context = capsule.product_context
    profile = product_context.get("category_profile", {})
    if not isinstance(profile, Mapping):
        profile = {}

    listing_text = _first_non_empty(
        product_context.get("listing_text"),
        capsule.quality_bar.get("video_read"),
    )
    marker = _product_marker(product_context, listing_text)
    listing_excerpt = _excerpt(listing_text)
    display_name = _first_non_empty(product_context.get("display_name"), marker)
    category = _clean_text(product_context.get("category"))
    market = _clean_text(product_context.get("market"))
    visual_world = _visual_world(product_context)
    proof_source = _proof_source(product_context)
    grounding_evidence = _grounding_evidence(
        product_context,
        listing_text,
        quality_bar=capsule.quality_bar,
    )
    rationale_detail = grounding_evidence or "needs product-specific listing detail"

    concept: dict[str, Any] = {
        "product_id": _clean_text(product_context.get("id")),
        "category_profile_id": _clean_text(product_context.get("category_profile_id")),
        "artifact_role": "phase_d_gate_input",
        "authoring_status": "provisional_not_final_copy",
        "listing_read": listing_excerpt,
        "core_tension": (
            f"{display_name} needs a product-specific reason to trust the listing"
            f" before any {category or 'category'} beat is generated."
        ),
        "visual_world": visual_world,
        "proof_source": proof_source,
        "grounding_evidence": grounding_evidence,
        "angle_name": "Provisional gate input: "
        + " / ".join(part for part in (display_name, category, market) if part),
        "angle_rationale": (
            "Provisional gate input for Phase D; carry listing evidence "
            f"({rationale_detail}) from {display_name}, not final authoring copy."
        ),
        "category_concept_requirements": list(profile.get("concept_requirements", ())),
    }
    concept_text = " ".join(
        _clean_text(concept.get(field)) for field in REQUIRED_CONCEPT_FIELDS
    )
    concept["anti_template_checks"] = _anti_template_checks(
        product_context=product_context,
        concept_text=concept_text,
        listing_read=concept["listing_read"],
        angle_rationale=concept["angle_rationale"],
        quality_bar=capsule.quality_bar,
    )
    findings = _deterministic_findings(concept)
    concept["taste_gate"] = {
        "status": "failed" if findings else "pending",
        "findings": findings,
    }
    return concept
