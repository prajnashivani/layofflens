# Shared contracts

The **only** coupling between frontend and backend.

| Artifact | Purpose |
|----------|---------|
| `openapi.yaml` | REST API consumed by the dashboard |
| `events/*.json` | RabbitMQ event payload schemas |

## Validation

```bash
make contract-check
```

## Frontend client generation

```bash
cd frontend/dashboard
npm run generate-api
```

## Rules

- Backend response shapes in `api-gateway` must match `openapi.yaml`.
- Event publishers/consumers must conform to `events/*.json`.
- Never import service code across service boundaries — only these contracts.
