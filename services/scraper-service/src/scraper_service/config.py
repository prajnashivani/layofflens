"""Service configuration."""

from __future__ import annotations

from layofflens_common.config import ServiceSettings


class Settings(ServiceSettings):
    service_name: str = "scraper-service"
    port: int = 8001
    redis_host: str = "localhost"
    redis_port: int = 6379
    bright_data_api_key: str = ""


settings = Settings()
