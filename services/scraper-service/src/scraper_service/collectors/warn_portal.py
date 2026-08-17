"""WARN portal collector — pure extraction logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class WarnRecord:
    employer_name: str
    state: str
    employee_count: int
    effective_date: str


def parse_warn_portal_payload(raw: dict[str, Any]) -> WarnRecord:
    """Map Scraper Studio output to a WARN record."""
    return WarnRecord(
        employer_name=str(raw["employer_name"]),
        state=str(raw.get("state", "CA")),
        employee_count=int(raw.get("employee_count", 0)),
        effective_date=str(raw.get("effective_date", "")),
    )
