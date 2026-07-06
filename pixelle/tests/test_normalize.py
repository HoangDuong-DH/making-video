from pixelle_video.pipelines.brief_to_native import _coerce_headline, normalize_native_data


def test_headline_string_to_list():
    data = {"beats": [{"headline": "XIN CHÀO"}]}
    out = normalize_native_data(data)
    assert out["beats"][0]["headline"] == [{"t": "XIN CHÀO"}]


def test_headline_list_of_str():
    data = {"beats": [{"headline": ["A", "B", {"t": "C", "hot": True}]}]}
    out = normalize_native_data(data)
    assert out["beats"][0]["headline"] == [
        {"t": "A"},
        {"t": "B"},
        {"t": "C", "hot": True},
    ]


def test_fillblend_invalid_coerced():
    data = {"theme": {"fillBlend": "screen"}, "beats": []}
    out = normalize_native_data(data)
    assert out["theme"]["fillBlend"] == "rgba(20,90,60,0.16)"

    valid = {"theme": {"fillBlend": "rgba(1,2,3,0.1)"}, "beats": []}
    out_valid = normalize_native_data(valid)
    assert out_valid["theme"]["fillBlend"] == "rgba(1,2,3,0.1)"


def test_strip_marker_pains():
    data = {"beats": [{"pains": ["✕ khô căng", "• cay"]}]}
    out = normalize_native_data(data)
    assert out["beats"][0]["pains"] == ["khô căng", "cay"]


def test_badges_clamped_to_3():
    data = {"beats": [{"badges": ["a", "b", "c", "d"]}]}
    out = normalize_native_data(data)
    assert out["beats"][0]["badges"] == ["a", "b", "c"]


def test_size_word_coerced():
    data = {"beats": [{"size": "xl"}]}
    out = normalize_native_data(data)
    assert isinstance(out["beats"][0]["size"], int)
    assert out["beats"][0]["size"] == 80


def test_coerce_headline_direct():
    """Direct unit coverage of _coerce_headline itself (not just via normalize_native_data)."""
    assert _coerce_headline("XIN CHÀO") == [{"t": "XIN CHÀO"}]
    assert _coerce_headline(["A", "B"]) == [{"t": "A"}, {"t": "B"}]
    assert _coerce_headline([{"t": "C", "hot": True}]) == [{"t": "C", "hot": True}]
def test_flattens_nested_beat_payload_from_llm():
    data = {
        "beats": [
            {
                "type": "footageCaption",
                "dur": 90,
                "footageCaption": {
                    "src": "sn_hero.png",
                    "headline": "SERUM OC SEN",
                    "bottle": "cut_snail_full.png",
                },
                "voiceover_lines": ["Serum oc sen cho lan da mem hon."],
            }
        ]
    }

    out = normalize_native_data(data)
    beat = out["beats"][0]

    assert "footageCaption" not in beat
    assert beat["src"] == "sn_hero.png"
    assert beat["headline"] == [{"t": "SERUM OC SEN"}]
    assert beat["bottle"] is True
    assert "voiceover_lines" not in beat
    assert out["voiceover_lines"] == [
        {"id": "vo1", "beat_index": 0, "text": "Serum oc sen cho lan da mem hon."}
    ]


def test_merges_existing_and_per_beat_voiceover_lines():
    data = {
        "voiceover_lines": [{"id": "hook", "beat_index": 0, "text": "Cau mo dau."}],
        "beats": [
            {"type": "footageCaption", "voiceover_lines": ["Cau them."]},
            {
                "type": "trust",
                "voiceover_lines": [{"id": "trust_vo", "text": "Cau niem tin."}],
            },
        ],
    }

    out = normalize_native_data(data)

    assert out["voiceover_lines"] == [
        {"id": "hook", "beat_index": 0, "text": "Cau mo dau."},
        {"id": "vo2", "beat_index": 0, "text": "Cau them."},
        {"id": "trust_vo", "beat_index": 1, "text": "Cau niem tin."},
    ]
