"""Watch rule matching — pure logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class WatchRule:
    name: str
    min_confidence: float
    employer_pattern: str | None = None
    state: str | None = None


def matches_rule(signal: dict[str, Any], rule: WatchRule) -> bool:
    if signal.get("confidence_score", 0) < rule.min_confidence:
        return False
    if rule.state and signal.get("state") != rule.state:
        return False
    if rule.employer_pattern:
        name = signal.get("employer_name", "").lower()
        if rule.employer_pattern.lower() not in name:
            return False
    return True
