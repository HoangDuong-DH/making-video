from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from adas_domains.video_plan_authoring.eval_store import record_outcome


def seed_eval_store(
    store_path: Path,
    *,
    product_id: str,
    run_id: str,
    report_brief: Mapping[str, Any],
    report_plan: Mapping[str, Any],
    render_path: str = "",
) -> dict[str, Any]:
    brief = {"product": product_id, "run_id": run_id, **dict(report_brief)}
    plan = {"run_id": run_id, **dict(report_plan)}
    return record_outcome(
        store_path,
        product=product_id,
        brief=brief,
        plan=plan,
        render_path=render_path,
        human_rating=None,
        human_notes="pending",
        taste_issues=[],
    )
