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
