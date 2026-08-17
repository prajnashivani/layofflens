"""Service configuration."""

from __future__ import annotations

from layofflens_common.config import ServiceSettings


class Settings(ServiceSettings):
    service_name: str = "correlation-service"
    port: int = 8003
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "correlation"
    postgres_user: str = "layofflens"
    postgres_password: str = "changeme_local_only"
    clickhouse_host: str = "localhost"
    clickhouse_port: int = 8123


settings = Settings()
