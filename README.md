# LayoffLens

Monorepo for layoff signal detection: five independently deployable backend services, a React dashboard, and a versioned API contract as the only coupling between frontend and backend.

## Architecture

```
Browser → api-gateway (HTTP) → read model (Postgres)
                ↑
         signal.scored events

scraper-service → raw_record.scraped → normalization-service → record.normalized
                                              ↓
                                    correlation-service → signal.scored
                                              ↓
                                    alerting-service (email/webhook)
```

**Rules:**
1. No service imports another service's code — shared logic lives in `packages/layofflens-common`.
2. No service reads another service's database — integration is RabbitMQ events + `shared/contracts/`.

## Quick start

```bash
cd layofflens
cp .env.example .env
./scripts/setup.sh          # optional: checks Docker, creates venvs
make up                     # all services + infra
make up-obs                 # + OpenObserve / OTel (opt-in)
make test                   # unit tests for all services
```

## Repository layout

| Path | Purpose |
|------|---------|
| `services/` | Five deployable backend services |
| `frontend/dashboard/` | React + Vite dashboard |
| `shared/contracts/` | OpenAPI + event JSON schemas (only cross-team coupling) |
| `packages/layofflens-common/` | Shared Python lib: logging, OTel, RabbitMQ helpers |
| `infra/compose/` | Docker Compose stacks (dev, test, observability) |
| `infra/migrations/` | Alembic migrations, one folder per service |
| `observability/` | OTel collector config |
| `scripts/` | Local setup helpers |

## Services

| Service | Port | Owns |
|---------|------|------|
| api-gateway | 8000 | Denormalized read store, REST API |
| scraper-service | 8001 | Scraper Studio collectors, Celery |
| normalization-service | — | Canonical record mapping |
| correlation-service | — | Confidence scoring, ClickHouse |
| alerting-service | — | Watch rules, notifications |

## Development

```bash
# One service's unit tests
make test-scraper

# Integration tests (starts ephemeral deps)
make test-integration

# Lint all Python services
make lint

# Contract validation
make contract-check
```

## CI

Path-triggered workflows under `.github/workflows/` — a change to `alerting-service` does not rebuild `scraper-service`. `contracts.yml` runs on every PR.
