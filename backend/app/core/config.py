"""
Application configuration.

Loads settings from environment variables (see .env.example at the
project root). Uses pydantic-settings so values are validated and
type-coerced automatically, and so the same Settings object can be
imported anywhere in the app without re-reading the environment.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings, sourced from environment variables."""

    # ---- Application ----
    app_name: str = "Marine Engineering Analysis Platform"
    app_env: str = "development"
    app_debug: bool = True
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    # ---- API ----
    api_prefix: str = "/api/v1"
    api_version: str = "1.0.0"

    # ---- CORS ----
    cors_allowed_origins: str = "http://127.0.0.1:5500,http://localhost:5500"

    # ---- Database ----
    database_url: str = "sqlite:///./app.db"

    # ---- Engineering defaults ----
    default_unit_system: str = "metric"
    default_water_density: float = 1025.0  # kg/m3, standard seawater
    default_gravity: float = 9.81          # m/s2

    # ---- Report generation ----
    report_output_dir: str = "./backend/app/data/generated_reports"

    # ---- Logging ----
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse the comma-separated CORS origins string into a list."""
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    """
    Return a cached Settings instance.

    Using lru_cache means the .env file is read once per process,
    not on every import — call get_settings() wherever config is needed
    instead of instantiating Settings() directly.
    """
    return Settings()