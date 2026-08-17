"""Consume signal.scored events to update the read model."""

from __future__ import annotations

from layofflens_common import EventConsumer, EventEnvelope, get_logger

from api_gateway.config import settings
from api_gateway.read_model.store import upsert_filing

logger = get_logger(__name__)


def handle_signal_scored(envelope: EventEnvelope) -> None:
    payload = envelope.payload
    upsert_filing(
        filing_id=payload["signal_id"],
        employer_name=payload["employer_name"],
        state=payload.get("state", ""),
        employee_count=payload.get("employee_count", 0),
        confidence_score=payload["confidence_score"],
        effective_date=payload.get("effective_date", ""),
        sources=payload.get("sources", []),
    )
    logger.info(
        "read_model_updated",
        signal_id=payload["signal_id"],
        trace_id=envelope.trace_id,
    )


def start_consumer() -> None:
    consumer = EventConsumer(settings.rabbitmq_url, queue="api-gateway.inbox")
    consumer.consume(["signal.scored"], handle_signal_scored)
