from __future__ import annotations

from pathlib import Path

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.indexing.assets import asset_gap_report
from pixelle_video.indexing.category_profiles import (
    get_category_profile,
    validate_category_profile,
)
from pixelle_video.indexing.products import get_product
from pixelle_video.orchestrator import approve_paid_asset
from pixelle_video.orchestrator import verify_listing


def _listing_text(product: dict) -> str:
    identity = product.get("listing_visual_identity", {})
    notes = "; ".join(product.get("compliance_notes", ()))
    return (
        f"{product.get('display_name', product.get('id'))}. "
        f"Brand: {product.get('brand', '')}. "
        f"Category: {product.get('category', '')}. "
        f"Market: {product.get('market', '')}. "
        f"Origin: {product.get('origin', '')}. "
        f"Visual tone: {identity.get('tone', '')}. "
        f"Compliance notes: {notes}"
    ).strip()


def _quality_bar(product: dict) -> dict:
    identity = product.get("listing_visual_identity", {})
    palette = "/".join(identity.get("palette", ()))
    display_name = product.get("display_name", product.get("id", "product"))
    category = product.get("category", "product")
    market = product.get("market", "")
    tone = identity.get("tone", "product-specific trust")
    return {
        "video_read": f"{display_name} cho {category} {market}, tông {palette}, nghiêng {tone}.",
        "shot_variance": 6,
        "motion_energy": 5,
        "visual_density": 4,
    }


def build_product_context_capsule(root: Path, product_id: str) -> ContextCapsule:
    product = get_product(root, product_id)
    gap = asset_gap_report(root, product_id)
    generation_options = gap.get("generation_options", {})
    if isinstance(generation_options, dict):
        for asset_id in gap.get("paid_generatable_asset_ids", ()):
            option = generation_options.get(asset_id)
            if not isinstance(option, dict):
                continue
            approval = approve_paid_asset.latest_matching_approval(
                product_id,
                str(asset_id),
                generation_option=option,
                ledger_path=approve_paid_asset.default_ledger_path(root),
            )
            if approval:
                option["approval"] = {
                    "status": "approved",
                    "approved_budget_usd": approval.get("approved_budget_usd"),
                    "ts": approval.get("ts"),
                }
    present_assets = tuple(gap["present_asset_ids"])
    category_profile_id = product.get("category_profile_id")
    # human listing-verification evidence lives in an append-only ledger, never in
    # products.index.json — attribute lookups stay on the module so tests can
    # monkeypatch verify_listing.default_ledger_path with a tmp ledger
    listing_verified = verify_listing.is_listing_verified(
        product_id, ledger_path=verify_listing.default_ledger_path(root)
    )
    product_context = {
        **product,
        "listing_text": _listing_text(product),
        "listing_verified": listing_verified,
        "asset_gap": gap,
        "provenance": {
            "product": "confirmed",
            "listing_visual_identity": "confirmed",
            "listing_text": "inferred",
            "listing_verified": "confirmed",
            "asset_gap": "confirmed",
        },
    }
    if category_profile_id:
        try:
            profile = get_category_profile(root, str(category_profile_id))
        except KeyError:
            product_context["category_profile_error"] = str(category_profile_id)
        else:
            validation_errors = validate_category_profile(str(category_profile_id), profile)
            if validation_errors:
                product_context["category_profile_error"] = (
                    f"{category_profile_id} malformed: {'; '.join(validation_errors)}"
                )
            else:
                product_context["category_profile"] = profile
    else:
        product_context["category_profile_error"] = "missing"
    return ContextCapsule(
        task_intent="product_video_from_listing",
        product_context=product_context,
        assets=present_assets,
        prior_outputs=tuple(product.get("latest_outputs", ())),
        quality_bar=_quality_bar(product),
    )
