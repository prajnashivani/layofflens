"""Press release layoff signal collector."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PressSignal:
    employer_name: str
    headline: str
    confidence_hint: float


def score_press_headline(headline: str) -> PressSignal | None:
    lower = headline.lower()
    if "layoff" not in lower and "workforce" not in lower:
        return None
    return PressSignal(
        employer_name="unknown",
        headline=headline,
        confidence_hint=0.6,
    )
