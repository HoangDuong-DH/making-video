from adas_domains.video_plan_authoring.prompt import (
    CONSTRAINTS,
    INTERFACE,
    META_SYSTEM,
    build_meta_prompt,
    get_init_archive,
)


def test_video_plan_prompt_exposes_category_profile_without_global_cosmetics_framing():
    prompt_text = "\n".join((INTERFACE, CONSTRAINTS, META_SYSTEM))

    assert "category_profile" in prompt_text
    assert "compliance_domain" in prompt_text
    assert "cosmetic ad" not in prompt_text.lower()
    assert "cosmetics shop" not in prompt_text.lower()
    assert "cosmetics_vn" in prompt_text


def test_video_plan_seed_archive_uses_task_category_profile():
    archive = get_init_archive()
    combined_code = "\n".join(str(record["code"]) for record in archive)

    assert "category_profile" in combined_code
    assert "compliance_domain" in combined_code
    assert "my pham VN" not in combined_code
    assert "my pham" not in combined_code.lower()


def test_video_plan_meta_prompt_keeps_archive_domain_neutral():
    prompt = build_meta_prompt(get_init_archive(), top_k=1)

    assert "category_profile" in prompt
    assert "compliance_domain" in prompt
    assert "cosmetics shop" not in prompt.lower()
    assert "cosmetic ad" not in prompt.lower()
