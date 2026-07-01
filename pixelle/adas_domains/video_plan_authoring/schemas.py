"""
schemas — strict I/O contract for the VIDEO-PLAN domain (pydantic). Validates SHAPE only; domain rules
(>=3 shots, duration tolerance, compliance) live in the evaluator's hard gates. Standalone (no pixelle_video).
"""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

# transition vocabulary (mirrors pixelle_video.services.transitions.TRANSITIONS — kept in sync by hand; used as a
# SOFT signal in the evaluator, never a schema hard-fail, so drift degrades gracefully).
TRANSITIONS = {"cut", "dissolve", "fade_black", "wipe", "slide", "zoom", "whip"}


class Shot(BaseModel):
    role: str
    caption: str
    seconds: float
    transition_in: str = "cut"
    asset_ref: str = ""
    intent: str = ""
    energy: str = ""
    motion: str = ""

    @field_validator("role", "caption")
    @classmethod
    def _nonempty(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("role/caption must be a non-empty string")
        return v

    @field_validator("seconds")
    @classmethod
    def _pos(cls, v) -> float:
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0:
            raise ValueError("seconds must be a number > 0")
        return float(v)


class VideoPlan(BaseModel):
    target_seconds: float
    shots: list[Shot]
    cta: dict
    theme: str = ""

    @field_validator("target_seconds")
    @classmethod
    def _tpos(cls, v) -> float:
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0:
            raise ValueError("target_seconds must be a number > 0")
        return float(v)

    @field_validator("shots")
    @classmethod
    def _nonempty_shots(cls, v: list) -> list:
        if not v:
            raise ValueError("shots must be a non-empty list")
        return v

    @field_validator("cta")
    @classmethod
    def _cta_text(cls, v: dict) -> dict:
        if not isinstance(v, dict) or not str(v.get("text", "")).strip():
            raise ValueError("cta.text must be a non-empty string")
        return v


def validate_plan(raw) -> dict:
    """Coerce+validate a candidate's raw return into a VideoPlan. Returns {ok, output|error}."""
    try:
        p = VideoPlan.model_validate(raw)
        return {"ok": True, "output": p.model_dump()}
    except Exception as e:
        return {"ok": False, "error": f"video-plan schema invalid: {e}"}
