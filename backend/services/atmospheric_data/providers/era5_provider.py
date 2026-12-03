"""Copernicus ERA5 Historical Reanalysis Provider.

Official references:
- https://cds.climate.copernicus.eu/how-to-api
- https://confluence.ecmwf.int/display/CKB/ERA5%3A+data+documentation
"""
from datetime import datetime, timezone
from typing import Any, Dict, List
from ..processing.profile_builder import build_validated_profile
from ..processing.unit_conversion import geopotential_energy_to_geometric_m, hpa_to_pa
from ..schemas.atmospheric_metadata import AtmosphericMetadata, AtmosphericProviderInfo
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile
from .base_provider import BaseAtmosphericProvider, ProviderConfigurationError, ProviderFetchError

ERA5_PRESSURE_LEVELS_HPA = [
    1000, 975, 950, 925, 900, 850, 800, 700, 600, 500,
    400, 300, 250, 200, 150, 100, 70, 50, 30, 20, 10, 5, 1,
]


class ERA5Provider(BaseAtmosphericProvider):
    """Copernicus CDS ERA5 reanalysis provider (subset retrieval only)."""

    provider_id = "era5"

    def __init__(
        self,
        cds_api_url: str = "https://cds.climate.copernicus.eu/api",
        cds_api_key: str = "",
        timeout_s: float = 15.0,
        max_retries: int = 2,
    ) -> None:
        super().__init__(timeout_s=timeout_s, max_retries=max_retries)
        self.cds_api_url = cds_api_url.rstrip("/")
        self.cds_api_key = cds_api_key.strip()

    def get_status(self) -> AtmosphericProviderInfo:
        configured = bool(self.cds_api_key)
        return AtmosphericProviderInfo(
            provider_id=self.provider_id,
            name="Copernicus ERA5 Reanalysis",
            data_type="HISTORICAL_REANALYSIS",
            status="CONFIGURED" if configured else "ERA5 PROVIDER: NOT CONFIGURED",
            configured=configured,
            details=(
                "Copernicus CDS API key configured for subset retrieval."
                if configured
                else "Set COPERNICUS_CDS_API_KEY in .env (register at cds.climate.copernicus.eu)."
            ),
        )

    def build_cds_request(self, latitude_deg: float, longitude_deg: float, timestamp_utc: str) -> Dict[str, Any]:
        """Construct a small geographic/temporal subset request for CDS API."""
        dt = datetime.fromisoformat(timestamp_utc.replace("Z", "+00:00"))
        north = min(90.0, latitude_deg + 0.5)
        south = max(-90.0, latitude_deg - 0.5)
        west = max(-180.0, longitude_deg - 0.5)
        east = min(180.0, longitude_deg + 0.5)
        return {
            "product_type": "reanalysis",
            "format": "json",
            "variable": [
                "geopotential",
                "temperature",
                "u_component_of_wind",
                "v_component_of_wind",
                "relative_humidity",
            ],
            "pressure_level": [str(p) for p in ERA5_PRESSURE_LEVELS_HPA],
            "year": f"{dt.year:04d}",
            "month": f"{dt.month:02d}",
            "day": f"{dt.day:02d}",
            "time": f"{dt.hour:02d}:00",
            "area": [north, west, south, east],
        }

    def parse_era5_payload(
        self,
        payload: Dict[str, Any],
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
    ) -> AtmosphericProfile:
        """Decode structured ERA5 pressure-level dictionary into validated SI AtmosphericProfile."""
        raw_levels = payload.get("levels")
        if not isinstance(raw_levels, list) or not raw_levels:
            raise ProviderFetchError("ERA5 payload missing non-empty 'levels' list.")

        levels: List[AtmosphericLevel] = []
        for item in raw_levels:
            p_hpa = item.get("pressure_hpa")
            z_geo = item.get("geopotential_m2_s2")
            alt_m = item.get("altitude_m")
            if alt_m is None and z_geo is not None:
                alt_m = geopotential_energy_to_geometric_m(float(z_geo))
            if alt_m is None:
                continue

            levels.append(
                AtmosphericLevel(
                    altitude_m=float(alt_m),
                    geopotential_altitude_m=(float(z_geo) / 9.80665) if z_geo is not None else None,
                    temperature_k=float(item["temperature_k"]) if item.get("temperature_k") is not None else None,
                    pressure_pa=hpa_to_pa(float(p_hpa)) if p_hpa is not None else None,
                    relative_humidity_pct=(
                        float(item["relative_humidity_pct"])
                        if item.get("relative_humidity_pct") is not None
                        else None
                    ),
                    wind_u_m_s=float(item["u_wind_m_s"]) if item.get("u_wind_m_s") is not None else None,
                    wind_v_m_s=float(item["v_wind_m_s"]) if item.get("v_wind_m_s") is not None else None,
                )
            )

        meta = AtmosphericMetadata(
            data_type="HISTORICAL_REANALYSIS",
            provider="Copernicus CDS ERA5",
            dataset_identifier="reanalysis-era5-pressure-levels",
            data_source="Copernicus Climate Data Store (DATA TYPE: HISTORICAL REANALYSIS)",
            timestamp_utc=timestamp_utc,
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=latitude_deg,
            longitude_deg=longitude_deg,
            altitude_type="GEOPOTENTIAL_CONVERTED",
            grid_resolution_deg=0.25,
            warnings=["ERA5 is historical reanalysis, not a live operational launch-weather feed."],
        )
        return build_validated_profile(levels, meta)

    def retrieve_profile(
        self,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
        **kwargs,
    ) -> AtmosphericProfile:
        if not self.cds_api_key:
            raise ProviderConfigurationError(
                "ERA5 PROVIDER: NOT CONFIGURED. Set COPERNICUS_CDS_API_KEY in .env to enable CDS retrieval."
            )
        req_body = self.build_cds_request(latitude_deg, longitude_deg, timestamp_utc)
        url = f"{self.cds_api_url}/retrieve/v1/processes/reanalysis-era5-pressure-levels/execution"
        try:
            import httpx
            with httpx.Client(timeout=self.timeout_s) as client:
                resp = client.post(
                    url,
                    json={"inputs": req_body},
                    headers={"PRIVATE-TOKEN": self.cds_api_key},
                )
                resp.raise_for_status()
                return self.parse_era5_payload(resp.json(), latitude_deg, longitude_deg, timestamp_utc)
        except Exception as exc:
            raise ProviderFetchError(f"ERA5 retrieval failed: {exc}") from exc
