from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class ContextCapsule:
    task_intent: str
    source_video: Mapping[str, Any] = field(default_factory=dict)
    product_context: Mapping[str, Any] = field(default_factory=dict)
    visual_beats: tuple[Any, ...] = ()
    audio_constraints: Mapping[str, Any] = field(default_factory=dict)
    quality_bar: Mapping[str, Any] = field(default_factory=dict)
    assets: tuple[str, ...] = ()
    prior_outputs: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentStep:
    name: str
    reason: str
    required: bool = True


@dataclass(frozen=True)
class AgentPlan:
    task_intent: str
    steps: tuple[AgentStep, ...]
    risks: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentIssue:
    code: str
    severity: str
    message: str
    line_id: str | None = None


@dataclass(frozen=True)
class IssueOwnership:
    code: str
    fix_owner: str
    safe_to_auto_run: bool
    requires_semantic_retry: bool


@dataclass(frozen=True)
class PatchAction:
    issue: AgentIssue
    fix_owner: str
    action: str
    safe_to_auto_run: bool
    attempts: int
