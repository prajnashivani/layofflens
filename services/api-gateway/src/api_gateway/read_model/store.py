"""Denormalized read store — built from signal.scored events."""

from __future__ import annotations

from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from api_gateway.config import settings


class Base(DeclarativeBase):
    pass


class FilingRow(Base):
    __tablename__ = "filings"

    id = Column(String, primary_key=True)
    employer_name = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False)
    employee_count = Column(Integer, nullable=False)
    confidence_score = Column(Float, nullable=False)
    effective_date = Column(String, nullable=False)
    sources = Column(String, nullable=False)


_engine = None
_SessionLocal: sessionmaker[Session] | None = None


def init_db() -> None:
    global _engine, _SessionLocal
    _engine = create_engine(settings.database_url)
    Base.metadata.create_all(_engine)
    _SessionLocal = sessionmaker(bind=_engine)


def get_session() -> Session:
    if _SessionLocal is None:
        init_db()
    assert _SessionLocal is not None
    return _SessionLocal()


def upsert_filing(
    filing_id: str,
    employer_name: str,
    state: str,
    employee_count: int,
    confidence_score: float,
    effective_date: str,
    sources: list[str],
) -> None:
    session = get_session()
    try:
        row = session.get(FilingRow, filing_id)
        if row is None:
            row = FilingRow(
                id=filing_id,
                employer_name=employer_name,
                state=state or "",
                employee_count=employee_count,
                confidence_score=confidence_score,
                effective_date=effective_date or "",
                sources=",".join(sources),
            )
            session.add(row)
        else:
            row.confidence_score = max(row.confidence_score, confidence_score)
            row.sources = ",".join(set(row.sources.split(",") + sources))
        session.commit()
    finally:
        session.close()


def list_filings(
    employer: str | None = None,
    state: str | None = None,
    min_confidence: float | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[FilingRow], int]:
    session = get_session()
    try:
        query = session.query(FilingRow)
        if employer:
            query = query.filter(FilingRow.employer_name.ilike(f"%{employer}%"))
        if state:
            query = query.filter(FilingRow.state == state)
        if min_confidence is not None:
            query = query.filter(FilingRow.confidence_score >= min_confidence)
        total = query.count()
        rows = query.offset(offset).limit(limit).all()
        return rows, total
    finally:
        session.close()


def get_filing(filing_id: str) -> FilingRow | None:
    session = get_session()
    try:
        return session.get(FilingRow, filing_id)
    finally:
        session.close()


def search_employers(query: str, limit: int = 10) -> list[FilingRow]:
    session = get_session()
    try:
        return (
            session.query(FilingRow)
            .filter(FilingRow.employer_name.ilike(f"%{query}%"))
            .order_by(FilingRow.confidence_score.desc())
            .limit(limit)
            .all()
        )
    finally:
        session.close()
