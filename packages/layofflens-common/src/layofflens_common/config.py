"""Base settings shared across services."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class ServiceSettings(BaseSettings):
    """Common environment configuration."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "unknown"
    log_level: str = "INFO"
    environment: str = "development"

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_user: str = "layofflens"
    rabbitmq_password: str = "changeme_local_only"
    rabbitmq_vhost: str = "/"

    otel_exporter_otlp_endpoint: str = "http://localhost:4317"
    otel_enabled: bool = False

    @property
    def rabbitmq_url(self) -> str:
        return (
            f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}"
            f"@{self.rabbitmq_host}:{self.rabbitmq_port}{self.rabbitmq_vhost}"
        )
