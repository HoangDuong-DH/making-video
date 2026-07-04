from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Sequence


@dataclass(frozen=True)
class PronunciationRule:
    pattern: str
    replacement: str
    flags: tuple[str, ...] = ()


def load_pronunciation_rules(path: str | Path) -> list[PronunciationRule]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        PronunciationRule(
            pattern=str(item["pattern"]),
            replacement=str(item["replacement"]),
            flags=tuple(item.get("flags", ())),
        )
        for item in data
    ]


def normalize_pronunciation(
    text: str,
    rules: Sequence[PronunciationRule],
) -> str:
    normalized = text
    for rule in rules:
        re_flags = re.IGNORECASE if "ignore_case" in rule.flags else 0
        normalized = re.sub(
            re.escape(rule.pattern),
            rule.replacement,
            normalized,
            flags=re_flags,
        )
    return normalized
