#!/usr/bin/env bash
# LayoffLens local setup — checks prerequisites and prepares dev environment.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> LayoffLens setup"

check_cmd() {
  if ! command -v "$1" &>/dev/null; then
    echo "ERROR: '$1' not found. Install it before continuing."
    exit 1
  fi
}

check_cmd docker
check_cmd python3

if ! docker compose version &>/dev/null; then
  echo "ERROR: 'docker compose' plugin not found."
  exit 1
fi

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example — review secrets before production use."
fi

SERVICES=(
  scraper-service
  normalization-service
  correlation-service
  alerting-service
  api-gateway
)

for svc in "${SERVICES[@]}"; do
  venv="services/$svc/.venv"
  if [[ ! -d "$venv" ]]; then
    echo "Creating venv for $svc"
    python3 -m venv "$venv"
    "$venv/bin/pip" install -q --upgrade pip
    "$venv/bin/pip" install -q -e "../../packages/layofflens-common[dev]"
    "$venv/bin/pip" install -q -e ".[dev]"
  fi
done

if [[ -d frontend/dashboard ]] && command -v npm &>/dev/null; then
  if [[ ! -d frontend/dashboard/node_modules ]]; then
    echo "Installing frontend dependencies"
    (cd frontend/dashboard && npm install)
  fi
fi

echo ""
echo "Setup complete. Run:"
echo "  make up          # start all services"
echo "  make test        # run unit tests"
echo "  make up-obs      # optional observability stack"
