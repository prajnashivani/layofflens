COMPOSE_DEV := docker compose -f infra/compose/docker-compose.yml
COMPOSE_TEST := docker compose -f infra/compose/docker-compose.test.yml
COMPOSE_OBS := $(COMPOSE_DEV) -f infra/compose/docker-compose.observability.yml

SERVICES := scraper-service normalization-service correlation-service alerting-service api-gateway

.PHONY: up down up-obs down-obs test test-integration lint contract-check \
        test-scraper test-normalization test-correlation test-alerting test-gateway \
        build clean setup

up:
	$(COMPOSE_DEV) up -d --build

down:
	$(COMPOSE_DEV) down

up-obs:
	$(COMPOSE_OBS) up -d --build

down-obs:
	$(COMPOSE_OBS) down

build:
	$(COMPOSE_DEV) build

setup:
	./scripts/setup.sh

test: $(addprefix test-,$(SERVICES))

test-scraper:
	cd services/scraper-service && pytest tests/unit -q

test-normalization:
	cd services/normalization-service && pytest tests/unit -q

test-correlation:
	cd services/correlation-service && pytest tests/unit -q

test-alerting:
	cd services/alerting-service && pytest tests/unit -q

test-gateway:
	cd services/api-gateway && pytest tests/unit -q

test-integration:
	$(COMPOSE_TEST) up -d --wait
	@for svc in $(SERVICES); do \
		echo "=== integration: $$svc ==="; \
		cd services/$$svc && pytest tests/integration -q || exit 1; \
		cd ../..; \
	done
	$(COMPOSE_TEST) down

lint:
	@for svc in $(SERVICES); do \
		echo "=== lint: $$svc ==="; \
		cd services/$$svc && ruff check src tests && ruff format --check src tests && mypy src; \
		cd ../..; \
	done
	cd frontend/dashboard && npm run lint

contract-check:
	python scripts/validate_contracts.py

clean:
	$(COMPOSE_DEV) down -v --remove-orphans 2>/dev/null || true
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
