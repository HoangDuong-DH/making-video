from pixelle_video.services.auto_patch import apply_render_fixes


def _data(beat: dict) -> dict:
    return {"beats": [beat]}


def test_vo_overrun_extends_dur():
    data = _data({"type": "cta", "dur": 200})
    finding = {"kind": "vo_overrun", "beat": 0, "min_dur": 300}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert patched["beats"][0]["dur"] == 306  # min_dur(300) + pad(6)
    assert applied and not residual


def test_badges_overflow_trims():
    data = _data({"type": "footageCaption", "badges": ["a", "b", "c", "d", "e"]})
    finding = {"kind": "badges_overflow", "beat": 0, "keep": 3}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert len(patched["beats"][0]["badges"]) == 3
    assert applied and not residual


def test_sticker_overlap_bumps_yoff():
    data = _data({"bottleYoff": 0})
    finding = {"kind": "sticker_overlap", "beat": 0, "yoff_delta": 100}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert patched["beats"][0]["bottleYoff"] == 100
    assert applied and not residual


def test_bottle_tiny_raises_bottleH():
    data = _data({"bottleH": 300})
    finding = {"kind": "bottle_tiny", "beat": 0, "set_bottleH": 500}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert patched["beats"][0]["bottleH"] == 500
    assert applied and not residual


def test_headline_overflow_shrinks():
    data = _data({"size": 80})
    finding = {"kind": "headline_overflow", "beat": 0}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert patched["beats"][0]["size"] == 62
    assert applied and not residual


def test_asset_missing_is_residual():
    data = _data({"type": "footageCaption"})
    finding = {"kind": "asset_missing", "beat": 0}
    patched, applied, residual = apply_render_fixes(data, [finding])
    assert applied == []
    assert finding in residual


def test_input_not_mutated():
    original = _data({"type": "cta", "dur": 200})
    original_dur = original["beats"][0]["dur"]
    finding = {"kind": "vo_overrun", "beat": 0, "min_dur": 300}

    patched, applied, residual = apply_render_fixes(original, [finding])

    # original must be untouched (deepcopy proof)
    assert original["beats"][0]["dur"] == original_dur == 200
    # patched is a distinct object with the fix applied
    assert patched["beats"][0]["dur"] == 306
    assert patched is not original
