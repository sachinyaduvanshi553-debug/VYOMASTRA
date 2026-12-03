"""NOAA Global Forecast System (GFS) NOMADS Provider.

Official references:
- https://nomads.ncep.noaa.gov/
- https://www.nco.ncep.noaa.gov/pmb/products/gfs/nomads/
"""
from datetime import datetime, timezone
from typing import Any, Dict, List
from ..processing.profile_builder import build_validated_profile
from ..processing.unit_conversion import geopotential_to_geometric_m, hpa_to_pa
from ..schemas.atmospheric_metadata import AtmosphericMetadata, AtmosphericProviderInfo
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile
from .base_provider import BaseAtmosphericProvider, ProviderFetchError


class NOAAGFSProvider(BaseAtmosphericProvider):
    """NOAA GFS numerical weather prediction provider (selective NOMADS subset)."""

    provider_id = "noaa_gfs"

    def __init__(
        self,
        base_url: str = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl",
        timeout_s: float = 15.0,
        max_retries: int = 2,
    ) -> None:
        super().__init__(timeout_s=timeout_s, max_retries=max_retries)
        self.base_url = base_url

    def get_status(self) -> AtmosphericProviderInfo:
        return AtmosphericProviderInfo(
            provider_id=self.provider_id,
            name="NOAA GFS Forecast (NOMADS 0.25°)",
            data_type="NUMERICAL_WEATHER_PREDICTION",
            status="AVAILABLE_ON_DEMAND",
            configured=True,
            details="Public NOMADS endpoint configured (DATA TYPE: NUMERICAL WEATHER PREDICTION).",
        )

    def build_nomads_params(
        self,
        latitude_deg: float,
        longitude_deg: float,
        cycle_date: str,
        cycle_hour: str = "00",
        lead_hour: int = 0,
    ) -> Dict[str, str]:
        """Build selective geographic & variable query parameters for NOMADS GFS filter."""
        lon_360 = longitude_deg if longitude_deg >= 0 else longitude_deg + 360.0
        return {
            "file": f"gfs.t{cycle_hour}z.pgrb2.0p25.f{lead_hour:03d}",
            "var_TMP": "on",
            "var_HGT": "on",
            "var_RH": "on",
            "var_UGRD": "on",
            "var_VGRD": "on",
            "var_PRES": "on",
            "subregion": "",
            "leftlon": f"{max(0.0, lon_360 - 0.5):.2f}",
            "rightlon": f"{min(360.0, lon_360 + 0.5):.2f}",
            "toplat": f"{min(90.0, latitude_deg + 0.5):.2f}",
            "bottomlat": f"{max(-90.0, latitude_deg - 0.5):.2f}",
            "dir": f"/gfs.{cycle_date}/{cycle_hour}/atmos",
        }

    def parse_gfs_payload(
        self,
        payload: Dict[str, Any],
        latitude_deg: float,
        longitude_deg: float,
    ) -> AtmosphericProfile:
        """Parse decoded GFS forecast levels and metadata."""
        raw_levels = payload.get("levels")
        if not isinstance(raw_levels, list) or not raw_levels:
            raise ProviderFetchError("GFS payload missing non-empty 'levels' list (corrupt or missing forecast).")

        levels: List[AtmosphericLevel] = []
        for item in raw_levels:
            gph_m = item.get("geopotential_height_m")
            alt_m = item.get("altitude_m")
            if alt_m is None and gph_m is not None:
                alt_m = geopotential_to_geometric_m(float(gph_m))
            if alt_m is None:
                continue

            p_hpa = item.get("pressure_hpa")
            levels.append(
                AtmosphericLevel(
                    altitude_m=float(alt_m),
                    geopotential_altitude_m=float(gph_m) if gph_m is not None else None,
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

        valid_time = str(payload.get("valid_time_utc") or datetime.now(timezone.utc).isoformat())
        cycle_utc = str(payload.get("forecast_cycle_utc") or valid_time)
        lead_h = int(payload.get("forecast_lead_hours", 0))

        meta = AtmosphericMetadata(
            data_type="NUMERICAL_WEATHER_PREDICTION",
            provider="NOAA NCEP GFS",
            dataset_identifier="gfs.0p25.pgrb2",
            data_source="NOAA NOMADS (DATA TYPE: NUMERICAL WEATHER PREDICTION)",
            timestamp_utc=valid_time,
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=latitude_deg,
            longitude_deg=longitude_deg,
            altitude_type="GEOPOTENTIAL_CONVERTED",
            forecast_cycle_utc=cycle_utc,
            forecast_lead_hours=lead_h,
            grid_resolution_deg=0.25,
            warnings=["GFS is a numerical weather prediction model forecast, not a direct measurement."],
        )
        return build_validated_profile(levels, meta)

    def retrieve_profile(
        self,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
        **kwargs,
    ) -> AtmosphericProfile:
        dt = datetime.fromisoformat(timestamp_utc.replace("Z", "+00:00"))
        cycle_date = dt.strftime("%Y%m%d")
        cycle_hour = f"{(dt.hour // 6) * 6:02d}"
        lead_hour = int(kwargs.get("lead_hour", 0))
        params = self.build_nomads_params(latitude_deg, longitude_deg, cycle_date, cycle_hour, lead_hour)

        resp = self._http_get_with_retry(self.base_url, params=params)
        content_type = resp.headers.get("content-type", "")
        if "application/json" in content_type:
            return self.parse_gfs_payload(resp.json(), latitude_deg, longitude_deg)

        # Raw GRIB2 binary requires cfgrib/eccodes; report explicitly if binary GRIB2 returned without decoder
        if resp.content[:4] == b"GRIB":
            raise ProviderFetchError(
                "NOAA NOMADS returned binary GRIB2 (cfgrib/eccodes not installed on workstation). "
                "Use decoded JSON subset or install eccodes + cfgrib."
            )
        raise ProviderFetchError("Unexpected or corrupt NOAA GFS response format.")
