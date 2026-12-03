"""NOAA Integrated Global Radiosonde Archive (IGRA v2) Provider.

Official reference:
- https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive
"""
from datetime import datetime, timezone
from typing import List, Optional
from ..processing.profile_builder import build_validated_profile
from ..processing.spatial_interpolation import haversine_distance_km
from ..processing.unit_conversion import celsius_to_kelvin, geopotential_to_geometric_m, wind_speed_dir_to_uv
from ..schemas.atmospheric_metadata import AtmosphericMetadata, AtmosphericProviderInfo
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile
from .base_provider import BaseAtmosphericProvider, ProviderFetchError


class IGRAProvider(BaseAtmosphericProvider):
    """NOAA IGRA v2 radiosonde sounding parser and retriever."""

    provider_id = "igra"

    def __init__(
        self,
        base_url: str = "https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-y2d",
        timeout_s: float = 15.0,
        max_retries: int = 2,
    ) -> None:
        super().__init__(timeout_s=timeout_s, max_retries=max_retries)
        self.base_url = base_url.rstrip("/")

    def get_status(self) -> AtmosphericProviderInfo:
        return AtmosphericProviderInfo(
            provider_id=self.provider_id,
            name="NOAA IGRA v2 Radiosonde",
            data_type="RADIOSONDE_OBSERVATION",
            status="AVAILABLE_ON_DEMAND",
            configured=True,
            details="Public NCEI IGRA archive endpoint configured (DATA TYPE: RADIOSONDE OBSERVATION).",
        )

    def parse_igra_sounding_text(
        self,
        raw_text: str,
        target_lat_deg: float,
        target_lon_deg: float,
        station_lat_deg: Optional[float] = None,
        station_lon_deg: Optional[float] = None,
    ) -> AtmosphericProfile:
        """Parse IGRA v2 formatted sounding text into a validated SI AtmosphericProfile.

        IGRA v2 missing values (-9999 / -8888) are preserved as None.
        """
        lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
        if not lines or not lines[0].startswith("#"):
            raise ProviderFetchError("Invalid or corrupt IGRA v2 sounding header (missing '#' record).")

        header_parts = lines[0].split()
        station_id = header_parts[0].lstrip("#")
        year = int(header_parts[1])
        month = int(header_parts[2])
        day = int(header_parts[3])
        hour = int(header_parts[4]) if int(header_parts[4]) < 24 else 0
        obs_dt = datetime(year, month, day, hour, tzinfo=timezone.utc)
        obs_iso = obs_dt.isoformat().replace("+00:00", "Z")
        age_hours = round((datetime.now(timezone.utc) - obs_dt).total_seconds() / 3600.0, 2)

        # Optional lat/lon in header columns or caller metadata
        s_lat = station_lat_deg if station_lat_deg is not None else target_lat_deg
        s_lon = station_lon_deg if station_lon_deg is not None else target_lon_deg
        dist_km = round(haversine_distance_km(target_lat_deg, target_lon_deg, s_lat, s_lon), 2)

        def _parse_val(token: str, scale: float = 1.0) -> Optional[float]:
            clean = token.rstrip("AB")
            val = int(clean)
            if val in (-9999, -8888):
                return None
            return val * scale

        levels: List[AtmosphericLevel] = []
        for ln in lines[1:]:
            if ln.startswith("#"):
                break  # Only parse first sounding block
            parts = ln.split()
            if len(parts) < 8:
                continue
            pres_pa = _parse_val(parts[2], 1.0)  # IGRA pressure is in Pa
            gph_m = _parse_val(parts[3], 1.0)  # Geopotential height in m
            temp_c = _parse_val(parts[4], 0.1)  # Tenths of deg C
            rh_pct = _parse_val(parts[5], 0.1)  # Tenths of %
            wdir_deg = _parse_val(parts[6], 1.0)
            wspd_m_s = _parse_val(parts[7], 0.1)  # Tenths of m/s

            if gph_m is None:
                continue

            alt_m = geopotential_to_geometric_m(gph_m)
            temp_k = celsius_to_kelvin(temp_c) if temp_c is not None else None
            u_m_s, v_m_s = (
                wind_speed_dir_to_uv(wspd_m_s, wdir_deg)
                if (wspd_m_s is not None and wdir_deg is not None)
                else (None, None)
            )
            levels.append(
                AtmosphericLevel(
                    altitude_m=alt_m,
                    geopotential_altitude_m=gph_m,
                    temperature_k=temp_k,
                    pressure_pa=pres_pa,
                    relative_humidity_pct=rh_pct,
                    wind_u_m_s=u_m_s,
                    wind_v_m_s=v_m_s,
                )
            )

        if not levels:
            raise ProviderFetchError("IGRA sounding contained zero valid altitude levels.")

        warnings = [
            f"Radiosonde station {station_id} is {dist_km} km from target launch site; "
            "not an exact local launch-pad measurement."
        ]
        meta = AtmosphericMetadata(
            data_type="RADIOSONDE_OBSERVATION",
            provider="NOAA NCEI IGRA v2",
            dataset_identifier=f"igra2-{station_id}",
            data_source="NOAA IGRA v2 (DATA TYPE: RADIOSONDE OBSERVATION)",
            timestamp_utc=obs_iso,
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=s_lat,
            longitude_deg=s_lon,
            altitude_type="GEOPOTENTIAL_CONVERTED",
            station_id=station_id,
            station_distance_km=dist_km,
            observation_age_hours=age_hours,
            warnings=warnings,
        )
        return build_validated_profile(levels, meta)

    def retrieve_profile(
        self,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
        **kwargs,
    ) -> AtmosphericProfile:
        station_id = str(kwargs.get("station_id") or "").strip()
        if not station_id:
            raise ProviderFetchError("IGRA retrieval requires a 'station_id' (e.g., INM00043279 for Chennai).")
        url = f"{self.base_url}/{station_id}-data-beg2026.txt.zip"
        resp = self._http_get_with_retry(url)
        return self.parse_igra_sounding_text(
            resp.text,
            latitude_deg,
            longitude_deg,
            station_lat_deg=kwargs.get("station_lat_deg"),
            station_lon_deg=kwargs.get("station_lon_deg"),
        )
