"""Correlation service Postgres access — nothing else touches this."""

from __future__ import annotations

from sqlalchemy import Column, Float, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from correlation_service.config import settings


class Base(DeclarativeBase):
    pass


class SignalRecord(Base):
    __tablename__ = "signals"

    signal_id = Column(String, primary_key=True)
    employer_name = Column(String, nullable=False)
    confidence_score = Column(Float, nullable=False)


def get_session() -> Session:
    url = (
        f"postgresql://{settings.postgres_user}:{settings.postgres_password}"
        f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
    )
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    return factory()
