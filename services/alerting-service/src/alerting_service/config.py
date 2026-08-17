"""Service configuration."""

from __future__ import annotations

from layofflens_common.config import ServiceSettings


class Settings(ServiceSettings):
    service_name: str = "alerting-service"
    port: int = 8004



settings = Settings()
