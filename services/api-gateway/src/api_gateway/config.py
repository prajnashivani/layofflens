"""Service configuration."""

from __future__ import annotations

from layofflens_common.config import ServiceSettings


class Settings(ServiceSettings):
    service_name: str = "api-gateway"
    port: int = 8000
    cors_origins: str = "http://localhost:5173"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "gateway"
    postgres_user: str = "layofflens"
    postgres_password: str = "changeme_local_only"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
