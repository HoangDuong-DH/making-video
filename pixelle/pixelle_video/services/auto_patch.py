"""
auto_patch — DETERMINISTIC editor fixes (the 80%, ZERO LLM tokens, fully auditable).

Consumes the STRUCTURED findings from qa.check_render_rules and mechanically rewrites the NativeReel data dict
to clear the exact defects that caused every re-render in this project: sticker-on-cap, VO-overruns-beat,
>3 badges, tiny bottle, headline overflow. No vision, no model — pure dict math. Runs PRE-render (the lint
needs only the data + asset files + VO ffprobe, no MP4), so the deterministic loop converges with 0 renders.

apply_render_fixes(data, findings) -> (patched_copy, applied[], residual[])
  applied[]  = human strings of what changed   residual[] = findings it could NOT fix (→ optional 1 vision pass)
"""
from __future__ import annotations

from copy import deepcopy

_SIZE_STEPS = [80, 72, 62, 52]   # headline sizes, largest→smallest


def _beat(data: dict, i: int):
    beats = data.get("beats", [])
    return beats[i] if 0 <= i < len(beats) else None


def apply_render_fixes(data: dict, findings: list[dict], *, pad: int = 6,
                       yoff_clamp: int = 600, fix_soft: bool = True) -> tuple[dict, list, list]:
    """Mutate a COPY of data from the structured findings. Deterministic; never touches on-screen COPY
    (so compliance can't regress here), never invents beats/assets. Returns (patched, applied[], residual[])."""
    data = deepcopy(data)
    applied: list[str] = []
    residual: list[dict] = []
    for f in findings:
        kind = f.get("kind"); i = f.get("beat", -1)
        b = _beat(data, i)

        if kind == "vo_overrun" and b is not None:
            new_dur = int(f.get("min_dur", b.get("dur", 0))) + pad
            if new_dur > b.get("dur", 0):
                applied.append(f"beat#{i} dur {b.get('dur')}→{new_dur} (VO fit +{pad}f pad)")
                b["dur"] = new_dur
            else:
                residual.append(f)

        elif kind == "sticker_overlap" and b is not None:
            delta = min(int(f.get("yoff_delta", 0)), yoff_clamp)
            if delta > 0:
                old = b.get("bottleYoff", 0); b["bottleYoff"] = old + delta
                applied.append(f"beat#{i} bottleYoff {old}→{old + delta} (push bottle down, clear sticker)")
            else:
                residual.append(f)

        elif kind == "badges_overflow" and b is not None:
            keep = int(f.get("keep", 3))
            if isinstance(b.get("badges"), list) and len(b["badges"]) > keep:
                applied.append(f"beat#{i} badges {len(b['badges'])}→{keep}")
                b["badges"] = b["badges"][:keep]
            else:
                residual.append(f)

        elif kind == "bottle_tiny" and b is not None and fix_soft:
            new = int(f.get("set_bottleH", 500))
            if new > (b.get("bottleH") or 0):
                applied.append(f"beat#{i} bottleH {b.get('bottleH')}→{new} (prominence)")
                b["bottleH"] = new
            else:
                residual.append(f)

        elif kind == "headline_overflow" and b is not None and fix_soft:
            cur = b.get("size", 80)
            new = 62 if cur >= 70 else next((s for s in _SIZE_STEPS if s < cur), None)
            if new and new < cur:
                applied.append(f"beat#{i} size {cur}→{new} (headline overflow)")
                b["size"] = new
            else:
                residual.append(f)

        else:
            residual.append(f)   # asset_missing & anything not mechanically fixable

    return data, applied, residual
