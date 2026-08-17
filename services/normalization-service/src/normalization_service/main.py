"""Entrypoint for normalization-service."""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI

from normalization_service.config import settings
from layofflens_common import configure_logging, configure_tracing, get_logger

configure_logging(settings.service_name, settings.log_level)
configure_tracing(
    settings.service_name,
    settings.otel_exporter_otlp_endpoint,
    settings.otel_enabled,
)
logger = get_logger(__name__)

app = FastAPI(title="Normalization Service")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.service_name}


@app.on_event("startup")
def startup() -> None:
    logger.info("service_started", service=settings.service_name)


def main() -> None:
    uvicorn.run(
        "normalization_service.main:app",
        host="0.0.0.0",
        port=settings.port,
        log_config=None,
    )


if __name__ == "__main__":
    main()
