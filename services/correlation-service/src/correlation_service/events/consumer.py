"""Consume record.normalized, publish signal.scored."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from layofflens_common import EventConsumer, EventEnvelope, EventPublisher, get_logger

from correlation_service.config import settings
from correlation_service.scoring.confidence import score_confidence

logger = get_logger(__name__)


def handle_normalized(envelope: EventEnvelope) -> None:
    payload = envelope.payload
    sources = {payload["source"]}
    score = score_confidence(sources)

    signal = {
        "signal_id": str(uuid.uuid4()),
        "employer_name": payload["employer_name"],
        "state": payload.get("state"),
        "employee_count": payload.get("employee_count", 0),
        "confidence_score": score,
        "sources": list(sources),
        "effective_date": payload.get("effective_date"),
        "scored_at": datetime.now(UTC).isoformat(),
    }

    publisher = EventPublisher(settings.rabbitmq_url)
    publisher.publish(EventEnvelope(event_type="signal.scored", payload=signal))
    logger.info("signal_scored", signal_id=signal["signal_id"], score=score)


def start_consumer() -> None:
    consumer = EventConsumer(settings.rabbitmq_url, queue="correlation-service.inbox")
    consumer.consume(["record.normalized"], handle_normalized)
