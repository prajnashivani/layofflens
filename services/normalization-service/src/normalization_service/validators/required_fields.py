"""Required field validation — pure logic, no I/O."""

from __future__ import annotations

from typing import Any


REQUIRED = {"employer_name", "source", "scraped_at"}


def validate_raw_record(payload: dict[str, Any]) -> list[str]:
    return [field for field in REQUIRED if field not in payload or not payload[field]]
