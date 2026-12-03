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
    copernicus_cds_api_url: str = "https://cds.climate.copernicus.eu/api"
    copernicus_cds_api_key: str = ""
    noaa_gfs_base_url: str = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
    noaa_igra_base_url: str = "https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-y2d"
    noaa_api_token: str = ""
    imd_api_key: str = ""
    mosdac_api_key: str = ""
    nasa_earthdata_token: str = ""

    # Phase 5: Atmospheric Cache & Telemetry Storage / Streaming
    telemetry_storage_dir: str = "data/telemetry"
    atmospheric_cache_dir: str = "data/external/cache"
    atmospheric_cache_ttl_s: int = 3600
    max_telemetry_file_mb: int = 250
    ws_queue_capacity: int = 256
    http_timeout_s: float = 15.0
    http_max_retries: int = 2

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
