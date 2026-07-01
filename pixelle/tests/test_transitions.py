"""P1 transition-selector tests: prove transition choice ADAPTS to beat relationship/energy/position
(not one hardcoded crossfade). Pure logic, no render, no mocks."""
from pixelle_video.services.transitions import select_transition, plan_transitions, TRANSITIONS, EASINGS


def test_opening_reveals_from_black():
    t = select_transition(None, {"type": "footageCaption"}, 0, 5)
    assert t["type"] == "fade_black"

def test_same_role_is_hard_cut():
    t = select_transition({"type": "footageCaption"}, {"type": "footageCaption"}, 1, 5)
    assert t["type"] == "cut" and t["dur"] == 0

def test_section_break_fades_black():
    t = select_transition({"type": "footageCaption"}, {"type": "trust"}, 3, 5)
    assert t["type"] == "fade_black"

def test_high_energy_topic_change_zooms():
    # energy=high, role NOT a section → snappy zoom (not the default dissolve)
    t = select_transition({"type": "ingredientMacros"}, {"type": "demo", "energy": "high"}, 2, 5)
    assert t["type"] == "zoom" and t["dur"] <= 10

def test_default_topic_change_dissolves():
    t = select_transition({"type": "footageCaption"}, {"type": "painList"}, 1, 5)
    assert t["type"] == "dissolve"

def test_calm_dissolve_is_slower_than_high():
    calm = select_transition({"type": "x"}, {"type": "y", "energy": "calm"}, 1, 5)
    med = select_transition({"type": "x"}, {"type": "y", "energy": "medium"}, 1, 5)
    assert calm["dur"] >= med["dur"]           # calm content breathes longer

def test_explicit_override_wins():
    t = select_transition({"type": "footageCaption"}, {"type": "footageCaption", "transitionIn": "wipe"}, 1, 5)
    assert t["type"] == "wipe"                 # would otherwise be a hard cut (same role)

def test_override_bad_value_ignored():
    t = select_transition({"type": "a"}, {"type": "b", "transitionIn": "teleport"}, 1, 5)
    assert t["type"] in TRANSITIONS and t["type"] != "teleport"

def test_plan_transitions_aligned_and_valid():
    beats = [{"type": "footageCaption"}, {"type": "painList"}, {"type": "ingredientMacros"},
             {"type": "valueCards"}, {"type": "trust"}, {"type": "cta"}]
    plan = plan_transitions(beats)
    assert len(plan) == len(beats)
    assert plan[0]["type"] == "fade_black"                     # opening
    assert all(p["type"] in TRANSITIONS for p in plan)
    assert all(p["easing"] in EASINGS for p in plan)

def test_variety_not_all_same():
    # the whole point: a real beat list must NOT collapse to one transition everywhere (the old OV=12)
    beats = [{"type": "footageCaption"}, {"type": "footageCaption"}, {"type": "painList"},
             {"type": "trust"}, {"type": "cta", "energy": "high"}]
    kinds = {p["type"] for p in plan_transitions(beats)}
    assert len(kinds) >= 3                                      # varied by content, not monolithic
