"""Search REST routes."""

from __future__ import annotations

from fastapi import APIRouter, Query

from api_gateway.read_model.store import search_employers
from api_gateway.schemas.responses import SearchResponse, SearchResult

router = APIRouter(prefix="/v1/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search_route(q: str = Query(min_length=1)) -> SearchResponse:
    rows = search_employers(q)
    return SearchResponse(
        results=[
            SearchResult(
                employer_name=r.employer_name,
                confidence_score=r.confidence_score,
                latest_filing_id=r.id,
            )
            for r in rows
        ]
    )
