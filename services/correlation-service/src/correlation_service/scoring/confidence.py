"""Confidence scoring — pure logic, isolated from I/O."""

from __future__ import annotations

SOURCE_WEIGHTS = {
    "warn_portal": 0.5,
    "career_page": 0.3,
    "press": 0.2,
}


def score_confidence(sources: set[str]) -> float:
    """Score confidence by combining independent source signals."""
    if not sources:
        return 0.0
    total = sum(SOURCE_WEIGHTS.get(s, 0.1) for s in sources)
    return min(1.0, round(total, 2))
