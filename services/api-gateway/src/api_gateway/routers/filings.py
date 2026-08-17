"""Filings REST routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from api_gateway.read_model.store import get_filing, list_filings
from api_gateway.schemas.responses import Filing, FilingListResponse

router = APIRouter(prefix="/v1/filings", tags=["filings"])


def _row_to_filing(row: object) -> Filing:
    from api_gateway.read_model.store import FilingRow

    assert isinstance(row, FilingRow)
    return Filing(
        id=row.id,
        employer_name=row.employer_name,
        state=row.state,
        employee_count=row.employee_count,
        confidence_score=row.confidence_score,
        effective_date=row.effective_date,
        sources=row.sources.split(",") if row.sources else [],
    )


@router.get("", response_model=FilingListResponse)
def list_filings_route(
    employer: str | None = None,
    state: str | None = None,
    min_confidence: float | None = Query(default=None, ge=0, le=1),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
) -> FilingListResponse:
    rows, total = list_filings(employer, state, min_confidence, limit, offset)
    return FilingListResponse(
        items=[_row_to_filing(r) for r in rows],
        total=total,
    )


@router.get("/{filing_id}", response_model=Filing)
def get_filing_route(filing_id: str) -> Filing:
    row = get_filing(filing_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Filing not found")
    return _row_to_filing(row)
