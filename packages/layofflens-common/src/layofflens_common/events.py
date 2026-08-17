"""RabbitMQ event publishing and consumption."""

from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import pika

from layofflens_common.tracing import get_trace_id


@dataclass
class EventEnvelope:
    """Standard event wrapper with trace propagation."""

    event_type: str
    payload: dict[str, Any]
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str = field(default_factory=get_trace_id)
    timestamp: str = field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )

    def to_bytes(self) -> bytes:
        return json.dumps(
            {
                "event_id": self.event_id,
                "event_type": self.event_type,
                "trace_id": self.trace_id,
                "timestamp": self.timestamp,
                "payload": self.payload,
            }
        ).encode()

    @classmethod
    def from_bytes(cls, data: bytes) -> EventEnvelope:
        raw = json.loads(data)
        return cls(
            event_type=raw["event_type"],
            payload=raw["payload"],
            event_id=raw.get("event_id", str(uuid.uuid4())),
            trace_id=raw.get("trace_id", get_trace_id()),
            timestamp=raw.get("timestamp", datetime.now(UTC).isoformat()),
        )


class EventPublisher:
    """Publish events to a RabbitMQ exchange."""

    def __init__(self, rabbitmq_url: str, exchange: str = "layofflens.events") -> None:
        self._url = rabbitmq_url
        self._exchange = exchange

    def publish(self, envelope: EventEnvelope) -> None:
        params = pika.URLParameters(self._url)
        connection = pika.BlockingConnection(params)
        try:
            channel = connection.channel()
            channel.exchange_declare(
                exchange=self._exchange, exchange_type="topic", durable=True
            )
            channel.basic_publish(
                exchange=self._exchange,
                routing_key=envelope.event_type,
                body=envelope.to_bytes(),
                properties=pika.BasicProperties(
                    content_type="application/json",
                    headers={"trace_id": envelope.trace_id},
                    delivery_mode=2,
                ),
            )
        finally:
            connection.close()


class EventConsumer:
    """Consume events from a RabbitMQ queue."""

    def __init__(
        self,
        rabbitmq_url: str,
        queue: str,
        exchange: str = "layofflens.events",
    ) -> None:
        self._url = rabbitmq_url
        self._queue = queue
        self._exchange = exchange

    def consume(
        self,
        routing_keys: list[str],
        handler: Callable[[EventEnvelope], None],
    ) -> None:
        params = pika.URLParameters(self._url)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        channel.exchange_declare(
            exchange=self._exchange, exchange_type="topic", durable=True
        )
        channel.queue_declare(queue=self._queue, durable=True)
        for key in routing_keys:
            channel.queue_bind(
                exchange=self._exchange, queue=self._queue, routing_key=key
            )

        def _callback(
            ch: pika.adapters.blocking_connection.BlockingChannel,
            method: pika.spec.Basic.Deliver,
            _properties: pika.BasicProperties,
            body: bytes,
        ) -> None:
            envelope = EventEnvelope.from_bytes(body)
            handler(envelope)
            ch.basic_ack(delivery_tag=method.delivery_tag)

        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=self._queue, on_message_callback=_callback)
        channel.start_consuming()
