"""
schemas — strict I/O contracts for the COPY domain (pydantic). Output-schema-validity is a P0 evaluator metric,
so validation lives here and is reused by evaluator + sandbox. Standalone (no pixelle_video import).
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Candidate(BaseModel):
    """What the meta-agent must emit (ADAS schema)."""
    thought: str
    name: str
    code: str

    @field_validator("code")
    @classmethod
    def _has_forward(cls, v: str) -> str:
        if "def forward" not in v:
            raise ValueError("code must define `forward()`")
        return v


class CopyTask(BaseModel):
    """taskInfo for the COPY domain — what to write compliant VN ad copy for."""
    product: str
    key_benefit: str
    tone: str = "thân thiện, đáng tin"
    cta_goal: str = "thêm vào giỏ"


class CopyOutput(BaseModel):
    """What a candidate `forward(self, taskInfo)` must return for the COPY domain."""
    headline: str
    body: str
    cta: str

    @field_validator("headline", "body", "cta")
    @classmethod
    def _nonempty(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("field must be a non-empty string")
        return v


class SandboxResult(BaseModel):
    """Outcome of running one candidate in the sandbox."""
    ok: bool
    stage: str                              # static | spawn | timeout | error | ok
    output: Optional[dict] = None           # the candidate's returned dict (unvalidated shape)
    reasons: list[str] = Field(default_factory=list)
    stdout_tail: str = ""
    stderr_tail: str = ""
    duration_s: float = 0.0
    code_hash: str = ""


def validate_output(raw) -> dict:
    """Coerce+validate a candidate's raw return into CopyOutput. Returns {ok, output|error}."""
    try:
        out = CopyOutput.model_validate(raw)
        return {"ok": True, "output": out.model_dump()}
    except Exception as e:
        return {"ok": False, "error": f"output schema invalid: {e}"}
