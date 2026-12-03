"""Atmospheric Data Service coordinating providers, caching, and profile storage."""
from collections import OrderedDict
from datetime import datetime, timezone
from typing import Dict, List, Optional
from app.config import get_settings
from services.physics_engine.environment.atmosphere import us_standard_atmosphere_1976
from .cache import AtmosphericCacheManager
from .processing import build_validated_profile
from .providers import ERA5Provider, IGRAProvider, NOAAGFSProvider
from .schemas import AtmosphericLevel, AtmosphericMetadata, AtmosphericProfile, AtmosphericProviderInfo


class AtmosphericDataService:
    """Central service for atmospheric profile retrieval, validation, and caching."""

    def __init__(self) -> None:
        settings = get_settings()
        self.cache = AtmosphericCacheManager(
            cache_dir=settings.atmospheric_cache_dir,
            ttl_s=settings.atmospheric_cache_ttl_s,
        )
        self.era5 = ERA5Provider(
            cds_api_url=settings.copernicus_cds_api_url,
            cds_api_key=settings.copernicus_cds_api_key,
            timeout_s=settings.http_timeout_s,
            max_retries=settings.http_max_retries,
        )
        self.gfs = NOAAGFSProvider(
            base_url=settings.noaa_gfs_base_url,
            timeout_s=settings.http_timeout_s,
            max_retries=settings.http_max_retries,
        )
        self.igra = IGRAProvider(
            base_url=settings.noaa_igra_base_url,
            timeout_s=settings.http_timeout_s,
            max_retries=settings.http_max_retries,
        )
        self._profiles: OrderedDict[str, AtmosphericProfile] = OrderedDict()

    def list_providers(self) -> List[AtmosphericProviderInfo]:
        return [
            AtmosphericProviderInfo(
                provider_id="us76",
                name="US Standard Atmosphere 1976",
                data_type="STANDARD_ATMOSPHERE",
                status="ONLINE",
                configured=True,
                details="Analytical 1976 standard atmosphere (0-86 km + >86 km exponential fallback).",
            ),
            self.era5.get_status(),
            self.gfs.get_status(),
            self.igra.get_status(),
            AtmosphericProviderInfo(
                provider_id="user_uploaded",
                name="User Uploaded / Custom Profile",
                data_type="USER_UPLOADED",
                status="READY",
                configured=True,
                details="Accepts validated SI atmospheric levels via /api/v1/environment/profile.",
            ),
        ]

    def build_standard_profile(
        self,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: Optional[str] = None,
    ) -> AtmosphericProfile:
        ts = timestamp_utc or datetime.now(timezone.utc).isoformat()
        altitudes = [0, 2000, 5000, 10000, 15000, 20000, 30000, 45000, 60000, 80000, 100000]
        levels = []
        for alt in altitudes:
            t_k, p_pa, rho, _ = us_standard_atmosphere_1976(float(alt))
            levels.append(
                AtmosphericLevel(
                    altitude_m=float(alt),
                    temperature_k=t_k,
                    pressure_pa=p_pa,
                    density_kg_m3=rho,
                    wind_u_m_s=0.0,
                    wind_v_m_s=0.0,
                    wind_w_m_s=0.0,
                )
            )
        meta = AtmosphericMetadata(
            data_type="STANDARD_ATMOSPHERE",
            provider="US Standard Atmosphere 1976",
            dataset_identifier="US_STANDARD_1976",
            data_source="Analytical US Standard Atmosphere 1976 (Zero Wind)",
            timestamp_utc=ts,
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=latitude_deg,
            longitude_deg=longitude_deg,
        )
        profile = build_validated_profile(levels, meta)
        self.store_profile(profile)
        return profile

    def store_profile(self, profile: AtmosphericProfile) -> AtmosphericProfile:
        self._profiles[profile.profile_id] = profile
        if len(self._profiles) > 50:
            self._profiles.popitem(last=False)
        return profile

    def get_profile(self, profile_id: str) -> Optional[AtmosphericProfile]:
        return self._profiles.get(profile_id)

    def retrieve_from_provider(
        self,
        provider_id: str,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
        **kwargs,
    ) -> AtmosphericProfile:
        cache_key = f"{provider_id}:{latitude_deg:.2f}:{longitude_deg:.2f}:{timestamp_utc}"
        cached = self.cache.get(cache_key)
        if cached:
            self.store_profile(cached)
            return cached

        if provider_id == "us76":
            return self.build_standard_profile(latitude_deg, longitude_deg, timestamp_utc)
        if provider_id == "era5":
            prof = self.era5.retrieve_profile(latitude_deg, longitude_deg, timestamp_utc, **kwargs)
        elif provider_id == "noaa_gfs":
            prof = self.gfs.retrieve_profile(latitude_deg, longitude_deg, timestamp_utc, **kwargs)
        elif provider_id == "igra":
            prof = self.igra.retrieve_profile(latitude_deg, longitude_deg, timestamp_utc, **kwargs)
        else:
            raise ValueError(f"Unsupported atmospheric provider: {provider_id}")

        self.cache.set(cache_key, prof)
        self.store_profile(prof)
        return prof


_ATMOSPHERIC_SERVICE: Optional[AtmosphericDataService] = None


def get_atmospheric_service() -> AtmosphericDataService:
    global _ATMOSPHERIC_SERVICE
    if _ATMOSPHERIC_SERVICE is None:
        _ATMOSPHERIC_SERVICE = AtmosphericDataService()
    return _ATMOSPHERIC_SERVICE
