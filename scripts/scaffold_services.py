#!/usr/bin/env python3
"""Generate service boilerplate files."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SERVICE_PYPROJECT = '''\
[project]
name = "{name}"
version = "0.1.0"
description = "{description}"
requires-python = ">=3.11"
dependencies = [
    "layofflens-common",
    "pydantic>=2.6.0",
    "pydantic-settings>=2.2.0",
{extra_deps}
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "mypy>=1.9.0",
    "ruff>=0.3.0",
    "httpx>=0.27.0",
]

[tool.uv.sources]
layofflens-common = {{ path = "../../packages/layofflens-common", editable = true }}

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/{package}"]

[tool.ruff]
line-length = 88
target-version = "py311"

[tool.mypy]
python_version = "3.11"
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
'''

DOCKERFILE = '''\
# syntax=docker/dockerfile:1

FROM python:3.11.9-slim-bookworm AS builder
WORKDIR /build
RUN pip install --no-cache-dir hatchling
COPY packages/layofflens-common /build/packages/layofflens-common
COPY services/{service}/ /build/services/{service}/
WORKDIR /build/services/{service}
RUN pip install --no-cache-dir /build/packages/layofflens-common .
RUN pip install --no-cache-dir .

FROM python:3.11.9-slim-bookworm AS runtime
RUN groupadd -r appuser && useradd -r -g appuser appuser
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY services/{service}/src/ /app/src/
ENV PYTHONPATH=/app/src
USER appuser
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \\
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:{health_port}/health')" || exit 1
CMD ["python", "-m", "{module}"]
'''

MAIN_TEMPLATE = '''\
"""Entrypoint for {service}."""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI

from {package}.config import settings
from layofflens_common import configure_logging, configure_tracing, get_logger

configure_logging(settings.service_name, settings.log_level)
configure_tracing(
    settings.service_name,
    settings.otel_exporter_otlp_endpoint,
    settings.otel_enabled,
)
logger = get_logger(__name__)

app = FastAPI(title="{title}")


@app.get("/health")
def health() -> dict[str, str]:
    return {{"status": "ok", "service": settings.service_name}}


@app.on_event("startup")
def startup() -> None:
    logger.info("service_started", service=settings.service_name)


def main() -> None:
    uvicorn.run(
        "{package}.main:app",
        host="0.0.0.0",
        port=settings.port,
        log_config=None,
    )


if __name__ == "__main__":
    main()
'''

CONFIG_TEMPLATE = '''\
"""Service configuration."""

from __future__ import annotations

from layofflens_common.config import ServiceSettings


class Settings(ServiceSettings):
    service_name: str = "{service}"
    port: int = {port}
{extra_fields}


settings = Settings()
'''

CONftest = '''\
import pytest


@pytest.fixture
def sample_employer() -> str:
    return "Acme Corp"
'''

UNIT_TEST = '''\
"""Unit tests for domain logic."""

from __future__ import annotations


def test_placeholder() -> None:
    assert True
'''

INTEGRATION_TEST = '''\
"""Integration tests — require docker-compose.test.yml deps."""

from __future__ import annotations

import pytest


@pytest.mark.integration
def test_service_health_placeholder() -> None:
    """Replace with real integration test against RabbitMQ/Postgres."""
    assert True
'''


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(content)


def scaffold_service(
    service: str,
    package: str,
    description: str,
    extra_deps: str,
    port: int,
    extra_config: str = "",
    health_port: int | None = None,
    is_fastapi: bool = True,
) -> None:
    base = ROOT / "services" / service
    hp = health_port or port

    write(
        base / "pyproject.toml",
        SERVICE_PYPROJECT.format(
            name=service.replace("-", "_"),
            description=description,
            extra_deps=extra_deps,
            package=package,
        ),
    )
    write(
        base / "Dockerfile",
        DOCKERFILE.format(service=service, module=package, health_port=hp),
    )
    write(
        base / "README.md",
        f"# {service}\n\n{description}\n\n```bash\npytest tests/unit\n```\n",
    )
    write(base / "tests/conftest.py", CONftest)
    write(base / "tests/unit/test_domain.py", UNIT_TEST)
    write(base / "tests/integration/test_events.py", INTEGRATION_TEST)

    src = base / "src" / package
    write(src / "__init__.py", f'"""{service} package."""\n')
    write(
        src / "config.py",
        CONFIG_TEMPLATE.format(
            service=service, port=port, extra_fields=extra_config
        ),
    )

    if is_fastapi:
        write(
            src / "main.py",
            MAIN_TEMPLATE.format(
                service=service,
                package=package,
                title=service.replace("-", " ").title(),
            ),
        )


# --- scraper-service ---
scaffold_service(
    "scraper-service",
    "scraper_service",
    "Scraper Studio collectors with Celery scheduling",
    '    "celery[redis]>=5.3.6",\n    "redis>=5.0.0",\n    "httpx>=0.27.0",\n    "fastapi>=0.110.0",\n    "uvicorn[standard]>=0.29.0",',
    8001,
    extra_config='    redis_host: str = "localhost"\n    redis_port: int = 6379\n    bright_data_api_key: str = ""',
    health_port=8001,
)

scraper_src = ROOT / "services/scraper-service/src/scraper_service"
for f in [
    "collectors/__init__.py",
    "collectors/warn_portal.py",
    "collectors/career_pages.py",
    "collectors/press.py",
    "tasks/__init__.py",
    "tasks/collector_tasks.py",
    "clients/__init__.py",
    "clients/bright_data.py",
    "events/__init__.py",
    "events/publisher.py",
]:
    write(scraper_src.parent / f.replace("scraper_service/", ""), "")

write(
    scraper_src / "collectors/warn_portal.py",
    '''\
"""WARN portal collector — pure extraction logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class WarnRecord:
    employer_name: str
    state: str
    employee_count: int
    effective_date: str


def parse_warn_portal_payload(raw: dict[str, Any]) -> WarnRecord:
    """Map Scraper Studio output to a WARN record."""
    return WarnRecord(
        employer_name=str(raw["employer_name"]),
        state=str(raw.get("state", "CA")),
        employee_count=int(raw.get("employee_count", 0)),
        effective_date=str(raw.get("effective_date", "")),
    )
''',
)

write(
    scraper_src / "collectors/career_pages.py",
    '''\
"""Career page layoff signal collector."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CareerSignal:
    employer_name: str
    keyword_hits: list[str]


def detect_layoff_keywords(page_text: str) -> CareerSignal | None:
    keywords = ["workforce reduction", "layoff", "riff", "position eliminated"]
    hits = [k for k in keywords if k.lower() in page_text.lower()]
    if not hits:
        return None
    return CareerSignal(employer_name="unknown", keyword_hits=hits)
''',
)

write(
    scraper_src / "collectors/press.py",
    '''\
"""Press release layoff signal collector."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PressSignal:
    employer_name: str
    headline: str
    confidence_hint: float


def score_press_headline(headline: str) -> PressSignal | None:
    lower = headline.lower()
    if "layoff" not in lower and "workforce" not in lower:
        return None
    return PressSignal(
        employer_name="unknown",
        headline=headline,
        confidence_hint=0.6,
    )
''',
)

write(
    scraper_src / "clients/bright_data.py",
    '''\
"""Bright Data Scraper Studio API client."""

from __future__ import annotations

from typing import Any

import httpx


class BrightDataClient:
    """Thin HTTP client — the only place that touches the external API."""

    def __init__(self, api_key: str, base_url: str = "https://api.brightdata.com") -> None:
        self._api_key = api_key
        self._base_url = base_url

    def run_collector(self, collector_id: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{self._base_url}/dca/trigger",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={"collector_id": collector_id, "params": params or {}},
            )
            response.raise_for_status()
            return response.json()

    def self_heal(self, collector_id: str, run_id: str) -> dict[str, Any]:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{self._base_url}/dca/self_heal",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={"collector_id": collector_id, "run_id": run_id},
            )
            response.raise_for_status()
            return response.json()
''',
)

write(
    scraper_src / "events/publisher.py",
    '''\
"""Publish raw_record.scraped events."""

from __future__ import annotations

from typing import Any

from layofflens_common import EventEnvelope, EventPublisher

from scraper_service.config import settings


def publish_scraped_record(payload: dict[str, Any]) -> None:
    publisher = EventPublisher(settings.rabbitmq_url)
    envelope = EventEnvelope(event_type="raw_record.scraped", payload=payload)
    publisher.publish(envelope)
''',
)

write(
    scraper_src / "tasks/collector_tasks.py",
    '''\
"""Celery task definitions for scheduled collectors."""

from __future__ import annotations

from celery import Celery

from scraper_service.config import settings
from scraper_service.events.publisher import publish_scraped_record

celery_app = Celery(
    "scraper",
    broker=f"redis://{settings.redis_host}:{settings.redis_port}/0",
    backend=f"redis://{settings.redis_host}:{settings.redis_port}/1",
)


@celery_app.task(name="run_warn_collector")
def run_warn_collector() -> str:
    publish_scraped_record(
        {
            "source": "warn_portal",
            "employer_name": "Example Corp",
            "state": "CA",
            "employee_count": 100,
            "raw_payload": {},
            "scraped_at": "2026-01-01T00:00:00Z",
        }
    )
    return "ok"
''',
)

write(
    ROOT / "services/scraper-service/tests/unit/test_warn_portal.py",
    '''\
from scraper_service.collectors.warn_portal import parse_warn_portal_payload


def test_parse_warn_portal_payload() -> None:
    record = parse_warn_portal_payload(
        {"employer_name": "Acme", "state": "NY", "employee_count": 50}
    )
    assert record.employer_name == "Acme"
    assert record.state == "NY"
    assert record.employee_count == 50
''',
)

# --- normalization-service ---
scaffold_service(
    "normalization-service",
    "normalization_service",
    "Validates and maps raw records to canonical schema",
    '    "fastapi>=0.110.0",\n    "uvicorn[standard]>=0.29.0",',
    8002,
    health_port=8002,
)

norm_src = ROOT / "services/normalization-service/src/normalization_service"
write(norm_src / "validators/__init__.py", "")
write(
    norm_src / "validators/required_fields.py",
    '''\
"""Required field validation — pure logic, no I/O."""

from __future__ import annotations

from typing import Any


REQUIRED = {"employer_name", "source", "scraped_at"}


def validate_raw_record(payload: dict[str, Any]) -> list[str]:
    return [field for field in REQUIRED if field not in payload or not payload[field]]
''',
)
write(norm_src / "normalizers/__init__.py", "")
write(
    norm_src / "normalizers/warn_portal.py",
    '''\
"""Map WARN portal shape to canonical record."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any


def normalize_warn_portal(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "record_id": str(uuid.uuid4()),
        "employer_name": raw["employer_name"],
        "source": "warn_portal",
        "state": raw.get("state"),
        "employee_count": int(raw.get("employee_count", 0)),
        "effective_date": raw.get("effective_date"),
        "normalized_at": datetime.now(UTC).isoformat(),
    }
''',
)
write(
    norm_src / "schemas/canonical.py",
    '''\
"""Canonical record schema."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CanonicalRecord(BaseModel):
    record_id: str
    employer_name: str
    source: str
    state: str | None = None
    employee_count: int = Field(ge=0)
    effective_date: str | None = None
    normalized_at: str
''',
)
write(
    norm_src / "events/consumer.py",
    '''\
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
''',
)

write(
    ROOT / "services/normalization-service/tests/unit/test_validators.py",
    '''\
from normalization_service.validators.required_fields import validate_raw_record


def test_validate_missing_fields() -> None:
    errors = validate_raw_record({"employer_name": "Acme"})
    assert "source" in errors
    assert "scraped_at" in errors
''',
)

# --- correlation-service ---
scaffold_service(
    "correlation-service",
    "correlation_service",
    "Cross-source confidence scoring",
    '    "fastapi>=0.110.0",\n    "uvicorn[standard]>=0.29.0",\n    "sqlalchemy>=2.0.0",\n    "psycopg2-binary>=2.9.9",',
    8003,
    extra_config='    postgres_host: str = "localhost"\n    postgres_port: int = 5432\n    postgres_db: str = "correlation"\n    postgres_user: str = "layofflens"\n    postgres_password: str = "changeme_local_only"\n    clickhouse_host: str = "localhost"\n    clickhouse_port: int = 8123',
    health_port=8003,
)

corr_src = ROOT / "services/correlation-service/src/correlation_service"
write(
    corr_src / "scoring/confidence.py",
    '''\
"""Confidence scoring — pure logic, isolated from I/O."""

from __future__ import annotations

SOURCE_WEIGHTS = {
    "warn_portal": 0.5,
    "career_page": 0.3,
    "press": 0.2,
}


def score_confidence(sources: set[str]) -> float:
    """Score confidence by combining independent source signals."""
    if not sources:
        return 0.0
    total = sum(SOURCE_WEIGHTS.get(s, 0.1) for s in sources)
    return min(1.0, round(total, 2))
''',
)
write(
    corr_src / "repository/postgres.py",
    '''\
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
''',
)
write(
    corr_src / "events/consumer.py",
    '''\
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
''',
)

write(
    ROOT / "services/correlation-service/tests/unit/test_scoring.py",
    '''\
from correlation_service.scoring.confidence import score_confidence


def test_single_source_score() -> None:
    assert score_confidence({"warn_portal"}) == 0.5


def test_multi_source_score_capped_at_one() -> None:
    score = score_confidence({"warn_portal", "career_page", "press"})
    assert score == 1.0
''',
)

# --- alerting-service ---
scaffold_service(
    "alerting-service",
    "alerting_service",
    "Watch rule matching and notification dispatch",
    '    "fastapi>=0.110.0",\n    "uvicorn[standard]>=0.29.0",',
    8004,
    health_port=8004,
)

alert_src = ROOT / "services/alerting-service/src/alerting_service"
write(
    alert_src / "rules/matcher.py",
    '''\
"""Watch rule matching — pure logic."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class WatchRule:
    name: str
    min_confidence: float
    employer_pattern: str | None = None
    state: str | None = None


def matches_rule(signal: dict[str, Any], rule: WatchRule) -> bool:
    if signal.get("confidence_score", 0) < rule.min_confidence:
        return False
    if rule.state and signal.get("state") != rule.state:
        return False
    if rule.employer_pattern:
        name = signal.get("employer_name", "").lower()
        if rule.employer_pattern.lower() not in name:
            return False
    return True
''',
)
write(
    alert_src / "channels/email.py",
    '''\
"""Email notification channel."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from typing import Any


def send_email_alert(
    smtp_host: str,
    smtp_port: int,
    from_addr: str,
    to_addr: str,
    signal: dict[str, Any],
) -> None:
    msg = EmailMessage()
    msg["Subject"] = f"LayoffLens alert: {signal.get('employer_name')}"
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg.set_content(
        f"Confidence: {signal.get('confidence_score')}\\n"
        f"Sources: {signal.get('sources')}"
    )
    with smtplib.SMTP(smtp_host, smtp_port) as smtp:
        smtp.send_message(msg)
''',
)
write(
    alert_src / "channels/webhook.py",
    '''\
"""Webhook notification channel."""

from __future__ import annotations

from typing import Any

import httpx


def send_webhook_alert(url: str, signal: dict[str, Any]) -> None:
    with httpx.Client(timeout=10.0) as client:
        response = client.post(url, json=signal)
        response.raise_for_status()
''',
)
write(
    alert_src / "events/consumer.py",
    '''\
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
''',
)

write(
    ROOT / "services/alerting-service/tests/unit/test_matcher.py",
    '''\
from alerting_service.rules.matcher import WatchRule, matches_rule


def test_matches_high_confidence() -> None:
    rule = WatchRule(name="test", min_confidence=0.7)
    assert matches_rule({"confidence_score": 0.8, "employer_name": "Acme"}, rule)


def test_rejects_low_confidence() -> None:
    rule = WatchRule(name="test", min_confidence=0.9)
    assert not matches_rule({"confidence_score": 0.5}, rule)
''',
)

print("Services scaffolded.")
