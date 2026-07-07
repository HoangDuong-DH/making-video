from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from pixelle_video.indexing.category_profiles import load_category_profiles


PRODUCTS_PATH = Path("pixelle/data/products.index.json")


def load_products(root: Path) -> dict[str, Any]:
    data = json.loads((Path(root) / PRODUCTS_PATH).read_text(encoding="utf-8"))
    return dict(data.get("products", {}))


def get_product(root: Path, product_id: str) -> dict[str, Any]:
    products = load_products(root)
    if product_id not in products:
        raise KeyError(product_id)
    return dict(products[product_id])


def validate_products(root: Path, products: Mapping[str, Any]) -> list[str]:
    root = Path(root)
    errors: list[str] = []
    category_profiles = load_category_profiles(root)
    for product_id, product in products.items():
        if product_id != product.get("id"):
            errors.append(f"{product_id}.id mismatch")
        if not product.get("display_name"):
            errors.append(f"{product_id}.display_name missing")
        profile_id = product.get("category_profile_id")
        if not profile_id:
            errors.append(f"product {product_id} missing category_profile_id")
        elif profile_id not in category_profiles:
            errors.append(
                f"product {product_id} category_profile_id {profile_id} not found"
            )
        if not product.get("listing_visual_identity"):
            errors.append(f"{product_id}.listing_visual_identity missing")
        for script in product.get("vo_scripts", ()):
            if not (root / script).exists():
                errors.append(f"{product_id}.vo_scripts missing {script}")
        for brain_path in product.get("brain_data", ()):
            if brain_path and not (root / brain_path).exists():
                errors.append(f"warn: {product_id}.brain_data missing {brain_path}")
        for output in product.get("latest_outputs", ()):
            if output and not (root / output).exists():
                # renders live in gitignored out/ — absence on a fresh clone is expected, not an error (F2)
                errors.append(f"warn: {product_id}.latest_outputs missing {output}")
    return errors
