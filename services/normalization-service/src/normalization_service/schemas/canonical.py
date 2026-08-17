"""Canonical record schema."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CanonicalRecord(BaseModel):
    record_id: str
    employer_name: str
    source: str
    state: str | None = None
    employee_count: int = Field(ge=0)
    effective_date: str | None = None
    normalized_at: str
