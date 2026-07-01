from pixelle_video.services.qa import check_render_rules


def _kinds(findings, kind):
    return [f for f in findings if f.get("kind") == kind]


def test_returns_shape(tmp_path):
    data = {"beats": []}
    r = check_render_rules(data, public_dir=str(tmp_path))
    for key in ("ok", "warnings", "findings", "hard_count", "info"):
        assert key in r


def test_asset_missing_hard(tmp_path):
    # tmp_path is an EMPTY dir, so "nope.mp4" can never resolve -> asset_missing fires deterministically.
    data = {"beats": [{"type": "footageCaption", "src": "nope.mp4"}]}
    r = check_render_rules(data, public_dir=str(tmp_path))
    missing = _kinds(r["findings"], "asset_missing")
    assert missing
    assert all(f["hard"] is True for f in missing)
    assert r["hard_count"] >= 1


def test_badges_overflow_hard(tmp_path):
    # no `src` set -> no asset_missing noise; 4 badges (>3) is the only thing that should fire.
    data = {"beats": [{"type": "footageCaption", "badges": ["a", "b", "c", "d"]}]}
    r = check_render_rules(data, public_dir=str(tmp_path))
    overflow = _kinds(r["findings"], "badges_overflow")
    assert len(overflow) == 1
    assert overflow[0]["hard"] is True


def test_headline_overflow_soft(tmp_path):
    # 25-char line at size 80 (>20 chars, size>=70) triggers headline_overflow as a SOFT (taste) finding.
    data = {"beats": [{"type": "footageCaption", "headline": "A" * 25, "size": 80}]}
    r = check_render_rules(data, public_dir=str(tmp_path))
    overflow = _kinds(r["findings"], "headline_overflow")
    assert len(overflow) == 1
    assert overflow[0]["hard"] is False
