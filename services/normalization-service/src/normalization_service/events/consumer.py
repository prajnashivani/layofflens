"""Consume raw_record.scraped, publish record.normalized."""

from __future__ import annotations

from layofflens_common import EventConsumer, EventEnvelope, EventPublisher, get_logger

from normalization_service.config import settings
from normalization_service.normalizers.warn_portal import normalize_warn_portal
from normalization_service.validators.required_fields import validate_raw_record

logger = get_logger(__name__)


def handle_raw_record(envelope: EventEnvelope) -> None:
    errors = validate_raw_record(envelope.payload)
    if errors:
        logger.warning("validation_failed", errors=errors, trace_id=envelope.trace_id)
        return

    normalized = normalize_warn_portal(envelope.payload)
    publisher = EventPublisher(settings.rabbitmq_url)
    publisher.publish(
        EventEnvelope(event_type="record.normalized", payload=normalized)
    )
    logger.info("record_normalized", record_id=normalized["record_id"])


def start_consumer() -> None:
    consumer = EventConsumer(
        settings.rabbitmq_url, queue="normalization-service.inbox"
    )
    consumer.consume(["raw_record.scraped"], handle_raw_record)
