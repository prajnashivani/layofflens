# syntax=docker/dockerfile:1

FROM python:3.11.9-slim-bookworm AS builder
WORKDIR /build
RUN pip install --no-cache-dir hatchling
COPY packages/layofflens-common /build/packages/layofflens-common
COPY services/normalization-service/ /build/services/normalization-service/
WORKDIR /build/services/normalization-service
RUN pip install --no-cache-dir /build/packages/layofflens-common .
RUN pip install --no-cache-dir .

FROM python:3.11.9-slim-bookworm AS runtime
RUN groupadd -r appuser && useradd -r -g appuser appuser
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY services/normalization-service/src/ /app/src/
ENV PYTHONPATH=/app/src
USER appuser
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8002/health')" || exit 1
CMD ["python", "-m", "normalization_service"]
