# Infrastructure

Local development and test infrastructure for LayoffLens.

## Compose stacks

| File | Purpose |
|------|---------|
| `compose/docker-compose.yml` | Full dev stack: 5 services + dashboard + Postgres + RabbitMQ + Redis + ClickHouse + Mailhog |
| `compose/docker-compose.test.yml` | Ephemeral deps for integration tests |
| `compose/docker-compose.observability.yml` | Opt-in OpenObserve + OTel collector overlay |

## Quick commands

```bash
# From repo root
make up
make up-obs
make down
```

## Migrations

Each service owns migrations under `migrations/<service-name>/` (Alembic).  
`init-databases.sql` creates separate databases on the shared Postgres instance.

## Design notes

- **One Postgres server, five databases** — services never share a schema.
- **RabbitMQ** for async events; **Redis** for Celery (scraper-service only).
- **ClickHouse** for correlation-service analytics history.
- Pinned image tags, healthchecks on all infra services.
