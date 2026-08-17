"""Publish raw_record.scraped events."""

from __future__ import annotations

from typing import Any

from layofflens_common import EventEnvelope, EventPublisher

from scraper_service.config import settings


def publish_scraped_record(payload: dict[str, Any]) -> None:
    publisher = EventPublisher(settings.rabbitmq_url)
    envelope = EventEnvelope(event_type="raw_record.scraped", payload=payload)
    publisher.publish(envelope)
