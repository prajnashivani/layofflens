"""Pydantic response schemas — generated from shared/contracts/openapi.yaml."""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str


class Filing(BaseModel):
    id: str
    employer_name: str
    state: str
    employee_count: int
    confidence_score: float = Field(ge=0, le=1)
    effective_date: str
    sources: list[str]


class FilingListResponse(BaseModel):
    items: list[Filing]
    total: int


class SearchResult(BaseModel):
    employer_name: str
    confidence_score: float
    latest_filing_id: str | None = None


class SearchResponse(BaseModel):
    results: list[SearchResult]


class AlertRule(BaseModel):
    id: str
    name: str
    employer_pattern: str | None = None
    state: str | None = None
    min_confidence: float
    channels: list[str]


class AlertRuleCreate(BaseModel):
    name: str
    employer_pattern: str | None = None
    state: str | None = None
    min_confidence: float = 0.7
    channels: list[str]
    webhook_url: str | None = None


class AlertRuleListResponse(BaseModel):
    items: list[AlertRule]
