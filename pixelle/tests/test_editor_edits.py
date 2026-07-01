"""
test_editor_edits — apply_edits / editable_ops (pixelle_video/agents/editor_edits.py).

SECURITY-CRITICAL surface: the beat-TYPE guard added this session had ZERO coverage before this file.
Every assertion here was verified against the real module (_SIZE_TYPES, _BOTTLE_TYPES, _FIELD_TYPES,
_has_bottle, and the per-op branches in apply_edits) — no mocks, real imports only.
"""
from pixelle_video.agents.editor_edits import apply_edits, editable_ops


def _data():
    return {"beats": [
        {"type": "footageCaption", "bottle": True, "size": 80, "badges": ["a", "b"], "bottleYoff": 0},
        {"type": "painList"},
        {"type": "ingredientMacros", "items": []},
        {"type": "valueCards", "bottleH": 660},
        {"type": "trust", "stickerText": "XUẤT XỨ EU"},
        {"type": "cta", "urgency": "ƯU ĐÃI"},
    ]}


def _apply(op):
    return apply_edits(_data(), [op])


# ── set_size — guarded to _SIZE_TYPES = {"footageCaption"} only ─────────────────────────────
def test_set_size_only_footagecaption():
    _, ap, rej = _apply({"op": "set_size", "beat": 2, "size": 72})   # ingredientMacros
    assert ap == [] and rej
    _, ap, _ = _apply({"op": "set_size", "beat": 0, "size": 72})     # footageCaption
    assert ap


def test_set_size_rejects_value_outside_sizes():
    # footageCaption is the right TYPE but 73 is not in _SIZES={52,62,72,80}
    _, ap, rej = _apply({"op": "set_size", "beat": 0, "size": 73})
    assert ap == [] and rej
    assert "73" in rej[0][1]


# ── bump_yoff — guarded by _has_bottle() ─────────────────────────────────────────────────────
def test_bump_yoff_requires_bottle():
    _, ap, rej = _apply({"op": "bump_yoff", "beat": 1, "delta": 50})  # painList: no bottle
    assert ap == [] and rej
    _, ap, _ = _apply({"op": "bump_yoff", "beat": 3, "delta": 50})    # valueCards: bottle
    assert ap


def test_bump_yoff_clamped_to_400_and_accumulates():
    d, ap, _ = _apply({"op": "bump_yoff", "beat": 3, "delta": 99999})
    assert ap
    assert d["beats"][3]["bottleYoff"] == 400   # clamped to _YOFF_CLAMP
    # accumulates onto existing bottleYoff rather than overwriting
    data = _data()
    data, ap1, _ = apply_edits(data, [{"op": "bump_yoff", "beat": 0, "delta": 50}])
    data, ap2, _ = apply_edits(data, [{"op": "bump_yoff", "beat": 0, "delta": 30}])
    assert ap1 and ap2
    assert data["beats"][0]["bottleYoff"] == 80


def test_footagecaption_without_bottle_flag_has_no_bottle_to_bump():
    # footageCaption is a bottle-CAPABLE type, but _has_bottle() special-cases it on b["bottle"] truthiness
    data = {"beats": [{"type": "footageCaption", "bottle": False}]}
    _, ap, rej = apply_edits(data, [{"op": "bump_yoff", "beat": 0, "delta": 10}])
    assert ap == [] and rej


def test_steps_beat_needs_bottleh_set_to_count_as_having_bottle():
    # _has_bottle() special-cases "steps": bottle presence = bottleH is not None (not mere type membership)
    data = {"beats": [{"type": "steps"}]}
    _, ap, rej = apply_edits(data, [{"op": "bump_yoff", "beat": 0, "delta": 10}])
    assert ap == [] and rej
    data = {"beats": [{"type": "steps", "bottleH": 500}]}
    _, ap, _ = apply_edits(data, [{"op": "bump_yoff", "beat": 0, "delta": 10}])
    assert ap


# ── set_bottleH — guarded by _has_bottle(), clamped to [420, 1100] ──────────────────────────
def test_set_bottleh_requires_bottle():
    _, ap, rej = _apply({"op": "set_bottleH", "beat": 1, "bottleH": 600})  # painList: no bottle
    assert ap == [] and rej


def test_set_bottleh_clamped():
    d, ap, _ = _apply({"op": "set_bottleH", "beat": 3, "bottleH": 99999})
    assert ap
    assert d["beats"][3]["bottleH"] == 1100
    d, ap, _ = _apply({"op": "set_bottleH", "beat": 3, "bottleH": 1})
    assert ap
    assert d["beats"][3]["bottleH"] == 420


# ── trim_badges — only when b["badges"] is a list ────────────────────────────────────────────
def test_trim_badges_keeps_n_when_list_present():
    d, ap, _ = _apply({"op": "trim_badges", "beat": 0, "keep": 1})
    assert ap
    assert d["beats"][0]["badges"] == ["a"]


def test_trim_badges_rejected_when_no_badges_field():
    _, ap, rej = _apply({"op": "trim_badges", "beat": 1, "keep": 3})  # painList has no "badges"
    assert ap == [] and rej


# ── edit_copy — double guard: field ∈ _COPY_FIELDS AND beat.type ∈ _FIELD_TYPES[field] ──────
def test_edit_copy_field_type_guard():
    _, ap, _ = _apply({"op": "edit_copy", "beat": 4, "field": "stickerText", "text": "HÀNG EU"})  # trust has it
    assert ap
    _, ap, rej = _apply({"op": "edit_copy", "beat": 2, "field": "stickerText", "text": "X"})       # ingredientMacros
    assert ap == [] and rej


def test_edit_copy_rejects_field_not_in_copy_fields_at_all():
    # "headline" is not in _COPY_FIELDS regardless of beat type
    _, ap, rej = _apply({"op": "edit_copy", "beat": 0, "field": "headline", "text": "X"})
    assert ap == [] and rej
    assert "not an editable copy field" in rej[0][1]


def test_edit_copy_compliance_autorevert():
    d, ap, rej = _apply({"op": "edit_copy", "beat": 4, "field": "stickerText", "text": "ĐẶC TRỊ MỤN"})
    assert ap == [] and rej
    assert d["beats"][4]["stickerText"] == "XUẤT XỨ EU"   # reverted to original, not left corrupted
    assert "compliance" in rej[0][1]


def test_edit_copy_urgency_on_cta_applies_when_clean():
    d, ap, rej = _apply({"op": "edit_copy", "beat": 5, "field": "urgency", "text": "SỐ LƯỢNG CÓ HẠN"})
    assert ap and not rej
    assert d["beats"][5]["urgency"] == "SỐ LƯỢNG CÓ HẠN"


# ── reorder — order must be an exact permutation of beat indices ────────────────────────────
def test_reorder_permutation_only():
    _, ap, _ = apply_edits(_data(), [{"op": "reorder", "order": [5, 4, 3, 2, 1, 0]}])
    assert ap
    _, ap, rej = apply_edits(_data(), [{"op": "reorder", "order": [0, 0]}])
    assert ap == [] and rej


def test_reorder_actually_reorders_beats():
    d, ap, _ = apply_edits(_data(), [{"op": "reorder", "order": [1, 0, 2, 3, 4, 5]}])
    assert ap
    assert d["beats"][0]["type"] == "painList"
    assert d["beats"][1]["type"] == "footageCaption"


# ── unknown op / bad beat index ──────────────────────────────────────────────────────────────
def test_unknown_op_dropped():
    _, ap, rej = _apply({"op": "nuke", "beat": 0})
    assert ap == [] and rej
    assert "unknown op" in rej[0][1]


def test_bad_beat_index_rejected():
    _, ap, rej = _apply({"op": "set_size", "beat": 99, "size": 72})
    assert ap == [] and rej
    assert "bad/missing beat index" in rej[0][1]


# ── editable_ops — surfaced list must reflect what the guard would actually accept ──────────
def test_editable_ops_lists_only_valid():
    d = _data()
    assert "set_size" in editable_ops(d["beats"][0])     # footageCaption
    assert "set_size" not in editable_ops(d["beats"][2])  # ingredientMacros


def test_editable_ops_includes_bottle_ops_only_when_has_bottle():
    d = _data()
    ops = editable_ops(d["beats"][3])   # valueCards: type-eligible bottle beat
    assert "bump_yoff" in ops and "set_bottleH" in ops
    ops = editable_ops(d["beats"][1])   # painList: not a bottle type at all
    assert "bump_yoff" not in ops and "set_bottleH" not in ops


def test_editable_ops_includes_edit_copy_field_list_for_trust():
    ops = editable_ops({"type": "trust"})
    matches = [o for o in ops if o.startswith("edit_copy(")]
    assert matches, ops
    assert "stickerText" in matches[0] and "cardTitle" in matches[0] and "cardSub" in matches[0]


def test_editable_ops_fallback_when_beat_has_no_editable_surface():
    # a beat type that hits none of the guard maps and has no badges list
    ops = editable_ops({"type": "somethingUnknown"})
    assert ops == ["—(không sửa được qua data — bỏ qua beat này)"]
