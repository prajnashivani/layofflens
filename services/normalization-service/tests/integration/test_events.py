"""Integration tests — require docker-compose.test.yml deps."""

from __future__ import annotations

import pytest


@pytest.mark.integration
def test_service_health_placeholder() -> None:
    """Replace with real integration test against RabbitMQ/Postgres."""
    assert True
