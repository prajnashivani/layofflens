"""API Gateway entrypoint."""

from __future__ import annotations

import uuid

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry import trace

from api_gateway.config import settings
from api_gateway.read_model.store import init_db
from api_gateway.routers import alerts, filings, search
from api_gateway.schemas.responses import HealthResponse
from layofflens_common import configure_logging, configure_tracing, get_logger

configure_logging(settings.service_name, settings.log_level)
configure_tracing(
    settings.service_name,
    settings.otel_exporter_otlp_endpoint,
    settings.otel_enabled,
)
logger = get_logger(__name__)

app = FastAPI(title="LayoffLens API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def trace_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
    trace_id = request.headers.get("x-trace-id", uuid.uuid4().hex)
    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span("http_request") as span:
        span.set_attribute("http.route", request.url.path)
        span.set_attribute("trace_id", trace_id)
        response = await call_next(request)
        response.headers["x-trace-id"] = trace_id
        return response


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service=settings.service_name)


app.include_router(filings.router)
app.include_router(search.router)
app.include_router(alerts.router)


@app.on_event("startup")
def startup() -> None:
    init_db()
    logger.info("api_gateway_started", port=settings.port)


def main() -> None:
    uvicorn.run(
        "api_gateway.main:app",
        host="0.0.0.0",
        port=settings.port,
        log_config=None,
    )


if __name__ == "__main__":
    main()
