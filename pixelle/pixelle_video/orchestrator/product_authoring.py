from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable, Mapping

from pixelle_video.agents.contracts import ContextCapsule
from pixelle_video.indexing.bgm import resolve_bgm_file
from pixelle_video.indexing.assets import load_asset_manifest
from pixelle_video.indexing.project_index import find_repo_root
from pixelle_video.indexing.products import PRODUCTS_PATH, load_products
from pixelle_video.pipelines import brief_to_native
from pixelle_video.services.qa import check_render_rules


LLMComplete = Callable[[str], str]


def _as_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return list(value)
    if isinstance(value, tuple):
        return list(value)
    return []


def _gate(code: str, message: str, **extra: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "code": code,
        "severity": "blocking",
        "status": "pending",
        "message": message,
    }
    payload.update(extra)
    return payload


def _public_dir(root: Path) -> Path:
    return Path(root) / "openmontage" / "remotion-composer" / "public"


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _public_src(path: str) -> str:
    marker = "openmontage/remotion-composer/public/"
    normalized = str(path).replace("\\", "/")
    if marker in normalized:
        return normalized.split(marker, 1)[1]
    return Path(normalized).name


def _assets_for_product(root: Path, product_id: str, product: Mapping[str, Any]) -> dict[str, Any]:
    manifest = load_asset_manifest(root)
    listing_images: list[dict[str, Any]] = []
    footage: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    generatable: list[dict[str, Any]] = []
    bottle: dict[str, Any] | None = None
    voiceover_plan: dict[str, Any] = {"status": "not_configured"}

    for asset_id, asset in manifest.get("assets", {}).items():
        if asset.get("product_id") != product_id:
            continue
        kind = str(asset.get("kind", ""))
        status = str(asset.get("status", ""))
        path = str(asset.get("path", ""))
        entry: dict[str, Any] = {
            "id": asset_id,
            "kind": kind,
            "status": status,
            "provenance": asset.get("provenance", ""),
        }
        if path:
            entry["src"] = _public_src(path)
        if status == "present" and kind == "product_cutout" and path:
            bottle = dict(entry)
        elif status == "present" and kind == "listing_image" and path:
            listing_images.append(dict(entry))
        elif status == "present" and "footage" in kind and path:
            footage.append(dict(entry))
        elif status == "missing":
            missing.append(dict(entry))
        elif status == "generatable":
            generation = dict(asset.get("generation") or {})
            entry["generation"] = generation
            generatable.append(dict(entry))
            if kind == "voiceover":
                voiceover_plan = {
                    "status": "generatable",
                    "asset_id": asset_id,
                    "provider": generation.get("provider"),
                    "voice_recommendation": generation.get("voice_recommendation"),
                    "requires_token_api": generation.get("requires_token_api", False),
                    "scripts": _as_list(product.get("vo_scripts")),
                }

    return {
        "bottle": bottle or {},
        "listing_images": listing_images,
        "footage": footage,
        "missing": missing,
        "generatable": generatable,
        "voiceover_plan": voiceover_plan,
    }


def assemble_product_brief(
    capsule: ContextCapsule,
    concept: Mapping[str, Any],
    *,
    root: Path | None = None,
) -> dict[str, Any]:
    """Build the deterministic, product-scoped brief consumed by the semantic author.

    This deliberately omits prior outputs and registered brain_data. Past projects are
    encoded only through shared skill/rubric text, not as examples in the author prompt.
    """
    product = dict(capsule.product_context)
    product_id = str(product.get("id", ""))
    profile = dict(product.get("category_profile") or {})
    asset_gap = dict(product.get("asset_gap") or {})
    visual_identity = dict(product.get("listing_visual_identity") or {})
    repo_root = Path(root) if root else find_repo_root()
    asset_contract = _assets_for_product(repo_root, product_id, product)
    return {
        "product_id": product_id,
        "display_name": product.get("display_name"),
        "brand": product.get("brand"),
        "category": product.get("category"),
        "market": product.get("market"),
        "origin": product.get("origin"),
        "listing_context": dict(product.get("listing_context") or {}),
        "listing_text": product.get("listing_text", ""),
        "listing_visual_identity": visual_identity,
        "category_profile_id": product.get("category_profile_id"),
        "category_profile": profile,
        "quality_bar": dict(capsule.quality_bar),
        "concept": dict(concept),
        "assets": {
            **asset_contract,
            "present_asset_ids": _as_list(asset_gap.get("present_asset_ids")),
            "generatable_asset_ids": _as_list(asset_gap.get("generatable_asset_ids")),
            "missing_required_asset_ids": _as_list(
                asset_gap.get("missing_required_asset_ids")
            ),
            "generation_options": dict(asset_gap.get("generation_options") or {}),
        },
        "authoring_policy": {
            "prior_product_examples_allowed": False,
            "compliance_domain": profile.get("compliance_domain"),
            "claim_posture": profile.get("claim_posture"),
            "allowed_bgm_ids": _as_list(profile.get("bgm_registry")),
            "theme_palette_must_source": "listing_visual_identity",
            "requires_beats_rationale": True,
        },
    }


def _iter_strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        strings: list[str] = []
        for key, item in value.items():
            if key in {"src", "bgSrc", "bottle", "logo", "bgm"}:
                continue
            strings.extend(_iter_strings(item))
        return strings
    if isinstance(value, list | tuple):
        strings: list[str] = []
        for item in value:
            strings.extend(_iter_strings(item))
        return strings
    return []


def _caption_fingerprint(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def _caption_fingerprints(native_data: Mapping[str, Any]) -> set[str]:
    candidates: set[str] = set()
    for text in _iter_strings(native_data.get("beats", [])):
        fingerprint = _caption_fingerprint(text)
        if len(fingerprint) >= 24 and " " in fingerprint:
            candidates.add(fingerprint)
    return candidates


def _asset_srcs_from_brief(product_brief: Mapping[str, Any]) -> set[str]:
    assets = product_brief.get("assets", {})
    if not isinstance(assets, Mapping):
        return set()
    srcs: set[str] = set()
    bottle = assets.get("bottle")
    if isinstance(bottle, Mapping) and bottle.get("src"):
        srcs.add(str(bottle["src"]))
    for group in ("listing_images", "footage"):
        for item in _as_list(assets.get(group)):
            if isinstance(item, Mapping) and item.get("src"):
                srcs.add(str(item["src"]))
    return srcs


def _asset_refs_from_native_data(native_data: Mapping[str, Any]) -> set[str]:
    refs: set[str] = set()

    def visit(value: Any, parent_key: str = "") -> None:
        if isinstance(value, Mapping):
            for key, item in value.items():
                if key in {"src", "bgSrc", "bottle", "logo"} and isinstance(item, str) and item:
                    refs.add(item)
                visit(item, str(key))
        elif isinstance(value, list | tuple):
            for item in value:
                visit(item, parent_key)

    for key in ("bottle", "logo"):
        if isinstance(native_data.get(key), str) and native_data.get(key):
            refs.add(str(native_data[key]))
    visit(native_data.get("beats", []))
    return refs


def _generated_voiceover_refs(root: Path, product_id: str, native_data: Mapping[str, Any]) -> set[str]:
    refs: set[str] = set()
    prefix = f"{product_id}_vo"
    can_regenerate = bool(native_data.get("voiceover_lines"))
    beats = native_data.get("beats")
    if not isinstance(beats, list):
        return refs
    for beat in beats:
        if not isinstance(beat, Mapping):
            continue
        for vo in _as_list(beat.get("vos")):
            if not isinstance(vo, Mapping):
                continue
            src = str(vo.get("src", ""))
            if src.startswith(prefix) and (can_regenerate or (_public_dir(root) / src).exists()):
                refs.add(src)
    return refs


def _schema_shape_gates(native_data: Mapping[str, Any]) -> list[dict[str, Any]]:
    gates: list[dict[str, Any]] = []
    beats = native_data.get("beats")
    if not isinstance(beats, list):
        return gates
    for index, beat in enumerate(beats):
        if not isinstance(beat, Mapping):
            continue
        beat_type = beat.get("type")
        if isinstance(beat_type, str) and isinstance(beat.get(beat_type), Mapping):
            gates.append(
                _gate(
                    "SCHEMA_SHAPE_INVALID",
                    "NativeReel beat payload must be flat, not nested under its type key.",
                    beat_index=index,
                    beat_type=beat_type,
                )
            )
    return gates


def _resolve_bgm_reference(root: Path, native_data: Mapping[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    data = deepcopy(dict(native_data))
    bgm_id = data.get("bgm_id")
    if not bgm_id:
        return data, []
    try:
        data["bgm"] = resolve_bgm_file(root, str(bgm_id))
    except (KeyError, ValueError, OSError, json.JSONDecodeError) as exc:
        return data, [
            _gate(
                "BGM_REGISTRY_UNRESOLVED",
                "Authored native_data chose a bgm_id that cannot resolve to an engine file.",
                bgm_id=str(bgm_id),
                detail=str(exc),
            )
        ]
    return data, []


def prepare_native_data_for_render_gates(
    root: Path,
    native_data: Mapping[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    normalized = brief_to_native.normalize_native_data(deepcopy(dict(native_data)))
    return _resolve_bgm_reference(Path(root), normalized)


def _registered_native_data(root: Path, product_id: str) -> list[dict[str, Any]]:
    products = load_products(root)
    payloads: list[dict[str, Any]] = []
    for other_product_id, product in products.items():
        if other_product_id == product_id:
            continue
        for brain_path in _as_list(product.get("brain_data")):
            path = root / str(brain_path)
            if not path.exists():
                continue
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(payload, dict):
                payloads.append(payload)
    return payloads


def validate_native_data(
    root: Path,
    product_id: str,
    product_brief: Mapping[str, Any],
    native_data: Mapping[str, Any],
) -> list[dict[str, Any]]:
    gates: list[dict[str, Any]] = []
    gates.extend(_schema_shape_gates(native_data))
    render_data, bgm_gates = _resolve_bgm_reference(Path(root), native_data)
    gates.extend(bgm_gates)
    beats = native_data.get("beats")
    if not isinstance(beats, list) or not beats:
        gates.append(
            _gate(
                "AUTHORING_OUTPUT_INVALID",
                "Authored native_data must contain a non-empty beats list.",
            )
        )
    if not native_data.get("beats_rationale"):
        gates.append(
            _gate(
                "BEATS_RATIONALE_MISSING",
                "Authored native_data must explain how beats follow the product concept.",
            )
        )

    theme = native_data.get("theme")
    theme_source = None
    if isinstance(theme, Mapping):
        theme_source = theme.get("palette_source")
    theme_source = native_data.get("theme_provenance") or theme_source
    required_source = (
        product_brief.get("authoring_policy", {}).get("theme_palette_must_source")
        if isinstance(product_brief.get("authoring_policy"), Mapping)
        else None
    )
    if required_source and theme_source != required_source:
        gates.append(
            _gate(
                "PALETTE_PROVENANCE_MISSING",
                "Theme palette must declare listing_visual_identity provenance.",
            )
        )

    allowed_bgm_ids = set(
        _as_list(product_brief.get("authoring_policy", {}).get("allowed_bgm_ids"))
        if isinstance(product_brief.get("authoring_policy"), Mapping)
        else []
    )
    if allowed_bgm_ids and render_data.get("bgm_id") not in allowed_bgm_ids:
        gates.append(
            _gate(
                "BGM_PROFILE_MISMATCH",
                "Authored native_data must choose a bgm_id from the category profile registry.",
                allowed_bgm_ids=sorted(allowed_bgm_ids),
                actual_bgm_id=render_data.get("bgm_id"),
            )
        )

    allowed_asset_srcs = _asset_srcs_from_brief(product_brief)
    generated_voiceovers = _generated_voiceover_refs(Path(root), product_id, render_data)
    invalid_refs = sorted(
        _asset_refs_from_native_data(render_data) - allowed_asset_srcs - generated_voiceovers
    )
    if invalid_refs:
        gates.append(
            _gate(
                "ASSET_REFERENCE_INVALID",
                "Authored native_data references assets outside this product manifest.",
                invalid_asset_refs=invalid_refs,
            )
        )

    render_report = check_render_rules(render_data, public_dir=str(_public_dir(Path(root))))
    hard_findings = []
    for finding in render_report.get("findings", []):
        if not finding.get("hard"):
            continue
        if (
            finding.get("kind") == "asset_missing"
            and finding.get("field") == "vos"
            and finding.get("name") in generated_voiceovers
        ):
            continue
        hard_findings.append(finding)
    if hard_findings:
        gates.append(
            _gate(
                "STATIC_RENDER_RULES_FAILED",
                "Authored native_data failed static render rules and cannot be cached.",
                findings=hard_findings,
                warnings=list(render_report.get("warnings", [])),
            )
        )

    fingerprints = _caption_fingerprints(render_data)
    for other in _registered_native_data(Path(root), product_id):
        overlap = fingerprints & _caption_fingerprints(other)
        if overlap:
            gates.append(
                _gate(
                    "CLONE_SUSPECT",
                    "Authored captions overlap with registered brain_data for another product.",
                    matched_caption=sorted(overlap)[0],
                )
            )
            break
    return gates


def _cached_native_data(root: Path, product_id: str) -> tuple[dict[str, Any], Path] | None:
    product = load_products(root).get(product_id, {})
    for brain_path in reversed(_as_list(product.get("brain_data"))):
        path = root / str(brain_path)
        if not path.exists():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(payload, dict):
            return payload, path
    return None


def register_brain_data(root: Path, product_id: str, native_data_path: Path) -> bool:
    root = Path(root)
    registry_path = root / PRODUCTS_PATH
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    product = registry.setdefault("products", {}).setdefault(product_id, {"id": product_id})
    brain_data = product.setdefault("brain_data", [])
    cache_path = root / "pixelle" / "data" / "brain" / f"{product_id}.native_data.json"
    payload = json.loads(Path(native_data_path).read_text(encoding="utf-8"))
    _write_json(cache_path, payload)
    rel_path = cache_path.resolve().relative_to(root.resolve()).as_posix()
    product["brain_data"] = [rel_path]
    _write_json(registry_path, registry)
    return brain_data != [rel_path]


def author_product_native_data(
    *,
    root: Path,
    product_id: str,
    capsule: ContextCapsule,
    concept: Mapping[str, Any],
    run_dir: Path,
    allow_llm: bool,
    reauthor: bool = False,
    llm_complete: LLMComplete | None = None,
    register_cache: bool = True,
) -> dict[str, Any]:
    product_brief = assemble_product_brief(capsule, concept, root=root)
    if not reauthor:
        cached = _cached_native_data(Path(root), product_id)
        if cached is not None:
            native_data, path = cached
            native_data, prepare_gates = prepare_native_data_for_render_gates(root, native_data)
            gates = [*prepare_gates, *validate_native_data(root, product_id, product_brief, native_data)]
            if not gates or not allow_llm:
                return {
                    "status": "cached" if not gates else "blocked",
                    "product_brief": product_brief,
                    "native_data": native_data,
                    "native_data_path": str(path.resolve()),
                    "human_gates": gates,
                    "cache_registered": False,
                }

    if not allow_llm:
        return {
            "status": "not_requested",
            "product_brief": product_brief,
            "native_data": None,
            "native_data_path": "",
            "human_gates": [],
            "cache_registered": False,
        }

    if llm_complete is None:
        llm_complete = brief_to_native.make_claude_complete()

    try:
        native_data = brief_to_native.author_native_data(product_brief, llm_complete)
    except Exception as exc:
        return {
            "status": "blocked",
            "product_brief": product_brief,
            "native_data": None,
            "native_data_path": "",
            "human_gates": [
                _gate(
                    "AUTHORING_FAILED",
                    "LLM authoring failed before native_data could be produced.",
                    detail=str(exc),
                )
            ],
            "cache_registered": False,
        }

    native_data, prepare_gates = prepare_native_data_for_render_gates(root, native_data)
    native_data_path = Path(run_dir) / "native_data.json"
    _write_json(native_data_path, native_data)
    gates = [*prepare_gates, *validate_native_data(root, product_id, product_brief, native_data)]
    registered = (
        register_brain_data(root, product_id, native_data_path)
        if register_cache and not gates
        else False
    )
    return {
        "status": "authored" if not gates else "blocked",
        "product_brief": product_brief,
        "native_data": native_data,
        "native_data_path": str(native_data_path.resolve()),
        "human_gates": gates,
        "cache_registered": registered,
    }
