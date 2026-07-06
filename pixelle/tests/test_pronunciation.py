from pathlib import Path

from pixelle_video.services.pronunciation import (
    load_pronunciation_rules,
    normalize_pronunciation,
)


def test_replaces_toy_visual_term_from_data_file():
    # module-relative, NOT cwd-relative — pytest must pass from repo root AND from pixelle/ (F1 lesson)
    rules_path = Path(__file__).resolve().parents[1] / "pixelle_video" / "resources" / "pronunciation" / "vi_koc.json"

    rules = load_pronunciation_rules(rules_path)
    normalized = normalize_pronunciation(
        "LALA VISUAL co the bi doc sai, hay noi ngan gon.",
        rules,
    )

    assert "thẻ kích thích thị giác zig zag" in normalized
    assert "LALA VISUAL" not in normalized
