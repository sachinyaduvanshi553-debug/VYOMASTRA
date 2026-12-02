"""Application settings loaded from environment variables."""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized configuration for VYOMASTRA backend."""

    app_name: str = "VYOMASTRA"
    app_version: str = "0.1.0-alpha"
    app_env: str = "development"
    app_debug: bool = True
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Database: defaults to local SQLite for zero-config workstation startup;
    # set DATABASE_URL to postgresql+psycopg2://... for PostgreSQL + PostGIS.
    database_url: str = "sqlite:///./vyomastra.db"

    # Optional Redis URL
    redis_url: str = ""

    # External API keys (never logged or exposed in responses)
    cesium_ion_token: str = ""
    google_maps_3d_tiles_api_key: str = ""
    copernicus_cds_api_key: str = ""
    noaa_api_token: str = ""
    imd_api_key: str = ""
    mosdac_api_key: str = ""
    nasa_earthdata_token: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()
