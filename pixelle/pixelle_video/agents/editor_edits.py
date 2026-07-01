"""
editor_edits — the EDIT VOCABULARY the (optional) 1 vision pass may apply. SECURITY-CRITICAL surface.

A hallucinated patch must NEVER corrupt the data dict or sneak a non-compliant claim onto the screen. So every
op is a typed {op, beat, ...} validated against a whitelist, clamped to sane ranges, GUARDED by beat-TYPE (an op
is dropped if the target beat's renderer doesn't read that field — e.g. set_size on ingredientMacros), and — for
any COPY edit — re-linted through the deterministic VN compliance gate with AUTO-REVERT on failure. Unknown ops
are dropped.

apply_edits(data, ops) -> (patched_copy, applied[], rejected[(op, reason)])
editable_ops(beat)     -> human-readable list of ops that actually affect THIS beat (fed to the critic prompt)
"""
from __future__ import annotations

from copy import deepcopy

_SIZES = {52, 62, 72, 80}
_COPY_FIELDS = {"stickerText", "topSticker", "urgency", "button", "subLine", "subSticker", "cardTitle", "cardSub"}
_YOFF_CLAMP = 400
_BOTTLEH_MIN, _BOTTLEH_MAX = 420, 1100

# ── beat-TYPE capability map — which beat renderers actually read which field ────────────────
# (source of truth: NativeReel.tsx BeatView). Edits to a field a beat doesn't render are no-ops → reject them,
# so the critic can't "fix" e.g. a montage beat by setting a sticker that never appears.
_SIZE_TYPES = {"footageCaption"}                                   # only footageCaption passes beat.size to KCap
_BOTTLE_TYPES = {"footageCaption", "productChips", "valueCards", "steps", "trust", "cta"}
_FIELD_TYPES = {
    "stickerText": {"footageCaption", "productChips", "trust"},
    "topSticker": {"cta"}, "urgency": {"cta"}, "button": {"cta"},
    "subLine": {"productChips"}, "subSticker": {"valueCards"},
    "cardTitle": {"trust"}, "cardSub": {"trust"},
}


def _has_bottle(b: dict) -> bool:
    ty = b.get("type")
    if ty == "footageCaption":
        return bool(b.get("bottle"))
    if ty == "steps":
        return b.get("bottleH") is not None
    return ty in _BOTTLE_TYPES


def editable_ops(b: dict) -> list:
    """Ops that genuinely affect THIS beat — surfaced in the critic prompt so it targets the right beat/field."""
    ty = b.get("type"); ops: list = []
    if ty in _SIZE_TYPES:
        ops.append("set_size")
    if _has_bottle(b):
        ops += ["bump_yoff", "set_bottleH"]
    if isinstance(b.get("badges"), list):
        ops.append("trim_badges")
    fields = [fld for fld, types in _FIELD_TYPES.items() if ty in types]
    if fields:
        ops.append("edit_copy(" + "|".join(fields) + ")")
    return ops or ["—(không sửa được qua data — bỏ qua beat này)"]


def _beat(data: dict, i):
    beats = data.get("beats", [])
    return beats[i] if isinstance(i, int) and 0 <= i < len(beats) else None


def apply_edits(data: dict, ops: list[dict]) -> tuple[dict, list, list]:
    data = deepcopy(data)
    applied: list[str] = []
    rejected: list = []
    from pixelle_video.pipelines.brief_to_native import _lint_captions

    for op in ops or []:
        try:
            kind = op.get("op"); i = op.get("beat")

            if kind == "reorder":
                order = op.get("order", [])
                beats = data.get("beats", [])
                if isinstance(order, list) and sorted(order) == list(range(len(beats))):
                    data["beats"] = [beats[k] for k in order]
                    applied.append(f"reorder beats → {order}")
                else:
                    rejected.append((op, "order is not a permutation of beat indices"))
                continue

            b = _beat(data, i)
            if b is None:
                rejected.append((op, "bad/missing beat index"))
                continue
            ty = b.get("type")

            if kind == "set_size":
                if ty not in _SIZE_TYPES:
                    rejected.append((op, f"beat type '{ty}' has no settable headline size (only {sorted(_SIZE_TYPES)})"))
                    continue
                v = op.get("size")
                if v in _SIZES:
                    b["size"] = v; applied.append(f"beat#{i} size={v}")
                else:
                    rejected.append((op, f"size {v} not in {sorted(_SIZES)}"))

            elif kind == "bump_yoff":
                if not _has_bottle(b):
                    rejected.append((op, f"beat type '{ty}' renders no bottle to nudge"))
                    continue
                d = max(-_YOFF_CLAMP, min(_YOFF_CLAMP, int(op.get("delta", 0))))
                b["bottleYoff"] = b.get("bottleYoff", 0) + d
                applied.append(f"beat#{i} bottleYoff += {d}")

            elif kind == "set_bottleH":
                if not _has_bottle(b):
                    rejected.append((op, f"beat type '{ty}' renders no bottle to size"))
                    continue
                v = max(_BOTTLEH_MIN, min(_BOTTLEH_MAX, int(op.get("bottleH", 0))))
                b["bottleH"] = v; applied.append(f"beat#{i} bottleH={v}")

            elif kind == "trim_badges":
                k = int(op.get("keep", 3))
                if isinstance(b.get("badges"), list):
                    b["badges"] = b["badges"][:k]; applied.append(f"beat#{i} badges ≤ {k}")
                else:
                    rejected.append((op, "no badges on beat"))

            elif kind == "edit_copy":
                field = op.get("field"); text = op.get("text", "")
                if field not in _COPY_FIELDS:
                    rejected.append((op, f"field '{field}' not an editable copy field"))
                    continue
                if ty not in _FIELD_TYPES.get(field, set()):
                    rejected.append((op, f"beat type '{ty}' does not render field '{field}'"))
                    continue
                old = b.get(field)
                b[field] = text
                rep = _lint_captions(data)             # FAIL-CLOSED: a copy edit must re-pass compliance
                if rep.get("ok"):
                    applied.append(f"beat#{i} {field}={text!r}")
                else:
                    b[field] = old                     # AUTO-REVERT the offending edit
                    rejected.append((op, "compliance: " + "; ".join(rep.get("errors", []))))

            else:
                rejected.append((op, f"unknown op '{kind}'"))

        except Exception as e:
            rejected.append((op, f"error: {e}"))

    return data, applied, rejected
