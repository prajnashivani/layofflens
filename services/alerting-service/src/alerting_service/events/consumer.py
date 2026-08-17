"""Consume signal.scored and dispatch alerts."""

from __future__ import annotations

from layofflens_common import EventConsumer, EventEnvelope, get_logger

from alerting_service.config import settings
from alerting_service.rules.matcher import WatchRule, matches_rule

logger = get_logger(__name__)

DEFAULT_RULES = [
    WatchRule(name="high-confidence", min_confidence=0.7),
]


def handle_signal(envelope: EventEnvelope) -> None:
    signal = envelope.payload
    for rule in DEFAULT_RULES:
        if matches_rule(signal, rule):
            logger.info(
                "alert_matched",
                rule=rule.name,
                employer=signal.get("employer_name"),
                trace_id=envelope.trace_id,
            )


def start_consumer() -> None:
    consumer = EventConsumer(settings.rabbitmq_url, queue="alerting-service.inbox")
    consumer.consume(["signal.scored"], handle_signal)
