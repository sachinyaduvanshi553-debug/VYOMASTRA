"""Atmospheric data provenance, quality, and provider status schemas."""
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

AtmosphericDataType = Literal[
    "STANDARD_ATMOSPHERE",
    "HISTORICAL_REANALYSIS",
    "NUMERICAL_WEATHER_PREDICTION",
    "RADIOSONDE_OBSERVATION",
    "USER_UPLOADED",
]


class AtmosphericMetadata(BaseModel):
    """Provenance, source, and quality metadata for an atmospheric profile."""

    data_type: AtmosphericDataType
    provider: str
    dataset_identifier: str
    data_source: str
    timestamp_utc: str
    retrieval_timestamp_utc: str
    latitude_deg: float = Field(..., ge=-90.0, le=90.0)
    longitude_deg: float = Field(..., ge=-180.0, le=180.0)
    altitude_type: Literal["GEOMETRIC", "GEOPOTENTIAL_CONVERTED"] = "GEOMETRIC"
    units: Dict[str, str] = Field(
        default_factory=lambda: {
            "altitude": "m",
            "temperature": "K",
            "pressure": "Pa",
            "density": "kg/m^3",
            "wind_u": "m/s",
            "wind_v": "m/s",
            "wind_w": "m/s",
            "relative_humidity": "%",
        }
    )
    quality_flags: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    station_id: Optional[str] = None
    station_distance_km: Optional[float] = None
    observation_age_hours: Optional[float] = None
    forecast_cycle_utc: Optional[str] = None
    forecast_lead_hours: Optional[int] = None
    grid_resolution_deg: Optional[float] = None
    cached: bool = False


class AtmosphericProviderInfo(BaseModel):
    """Public status of an atmospheric data provider."""

    provider_id: str
    name: str
    data_type: AtmosphericDataType
    status: str
    configured: bool
    details: str
