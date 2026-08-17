"""Career page layoff signal collector."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CareerSignal:
    employer_name: str
    keyword_hits: list[str]


def detect_layoff_keywords(page_text: str) -> CareerSignal | None:
    keywords = ["workforce reduction", "layoff", "riff", "position eliminated"]
    hits = [k for k in keywords if k.lower() in page_text.lower()]
    if not hits:
        return None
    return CareerSignal(employer_name="unknown", keyword_hits=hits)
