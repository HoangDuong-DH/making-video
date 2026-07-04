from pathlib import Path

import pytest

from pixelle_video.indexing.products import get_product, load_products, validate_products


ROOT = Path(__file__).resolve().parents[2]


def test_snail_serum_product_is_canonical_and_has_visual_identity():
    product = get_product(ROOT, "snail_serum")

    assert product["id"] == "snail_serum"
    assert product["display_name"] == "Serum Ốc Sên Beauty Visage"
    assert product["listing_visual_identity"]["palette"] == ["cream", "navy", "gold"]
    assert product["listing_visual_identity"]["tone"] == "soft skincare trust"
    assert product["listing_visual_identity"]["reference_image_order"]


def test_product_registry_validation_requires_listing_visual_identity():
    products = load_products(ROOT)
    broken = dict(products)
    broken["snail_serum"] = dict(products["snail_serum"])
    broken["snail_serum"].pop("listing_visual_identity")

    errors = validate_products(ROOT, broken)

    assert "snail_serum.listing_visual_identity missing" in errors


def test_unknown_product_raises_key_error():
    with pytest.raises(KeyError):
        get_product(ROOT, "serum_oc_sen")


def test_product_registry_validation_requires_category_profile_id():
    products = load_products(ROOT)
    broken = dict(products)
    snail = dict(broken["snail_serum"])
    snail.pop("category_profile_id", None)
    broken["snail_serum"] = snail

    errors = validate_products(ROOT, broken)

    assert "product snail_serum missing category_profile_id" in errors


def test_product_registry_validation_rejects_unknown_category_profile_id():
    products = load_products(ROOT)
    broken = dict(products)
    snail = dict(broken["snail_serum"])
    snail["category_profile_id"] = "unknown_profile"
    broken["snail_serum"] = snail

    errors = validate_products(ROOT, broken)

    assert "product snail_serum category_profile_id unknown_profile not found" in errors
