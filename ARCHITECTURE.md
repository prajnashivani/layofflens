# LayoffLens Architecture

## Decisions (improvements over initial plan)

| Area | Choice | Rationale |
|------|--------|-----------|
| Infra layout | `infra/compose/` + `infra/migrations/` | Keeps compose files separate from SQL init scripts; mirrors local-setup's split without copying unrelated tooling |
| Shared Python code | `packages/layofflens-common/` | Versioned internal package — not cross-service imports, not duplicated in every service |
| Event contracts | `shared/contracts/events/*.json` | Async payloads documented alongside OpenAPI; frontend never imports these |
| Celery broker | Redis | RabbitMQ reserved for domain events; avoids overloading one broker |
| Postgres | One server, five databases | Cheaper local dev; still enforces "no cross-DB reads" |
| ClickHouse | correlation-service only | Analytics/scoring history; gateway read model stays in Postgres |
| Observability | OTel → collector → OpenObserve | Vendor-neutral instrumentation; opt-in overlay |
| API gateway | FastAPI | OpenAPI-native, matches contract-first approach |
| Frontend | React + Vite + feature folders | Self-contained features; typed API client mirrors contract |

## Service boundaries

Each service under `services/<name>/` is a deployable unit: `src/`, `tests/`, `Dockerfile`, `pyproject.toml`.

### Internal three-layer pattern

```
events/routers  →  domain/  →  repository/clients
   (I/O in)      (pure logic)    (I/O out)
```

## Event flow

```mermaid
flowchart LR
  S[scraper-service] -->|raw_record.scraped| N[normalization-service]
  N -->|record.normalized| C[correlation-service]
  C -->|signal.scored| A[alerting-service]
  C -->|signal.scored| G[api-gateway read model]
  G --> F[frontend dashboard]
```

## Trace propagation

1. `api-gateway` generates `x-trace-id` on each HTTP request.
2. Every RabbitMQ message carries `trace_id` in headers and envelope body.
3. All services log JSON with `service_name`, `trace_id`, `timestamp`, `level`, `message`.

## What is stubbed (MVP scaffold)

- Bright Data collector runs return synthetic data
- Event consumers are implemented but not auto-started alongside HTTP servers (wire in `main.py` startup when ready)
- Alert rules stored in-memory in api-gateway
- Alembic migration folders exist; run migrations before production use
- OpenAPI TypeScript codegen script is a placeholder (`npm run generate-api`)

## Local setup (local-setup style)

```bash
cd layofflens
cp .env.example .env
./scripts/setup.sh   # checks Docker, creates venvs
make up
```

Optional observability:

```bash
make up-obs
```
