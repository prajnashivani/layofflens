"""Alert rules REST routes (in-memory stub for MVP)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter

from api_gateway.schemas.responses import (
    AlertRule,
    AlertRuleCreate,
    AlertRuleListResponse,
)

router = APIRouter(prefix="/v1/alerts/rules", tags=["alerts"])

_RULES: list[AlertRule] = []


@router.get("", response_model=AlertRuleListResponse)
def list_rules() -> AlertRuleListResponse:
    return AlertRuleListResponse(items=_RULES)


@router.post("", response_model=AlertRule, status_code=201)
def create_rule(body: AlertRuleCreate) -> AlertRule:
    rule = AlertRule(
        id=str(uuid.uuid4()),
        name=body.name,
        employer_pattern=body.employer_pattern,
        state=body.state,
        min_confidence=body.min_confidence,
        channels=body.channels,
    )
    _RULES.append(rule)
    return rule
