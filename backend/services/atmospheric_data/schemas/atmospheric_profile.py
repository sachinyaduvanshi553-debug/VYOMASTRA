"""Unified SI atmospheric observation level and vertical profile schemas."""
from typing import List, Optional
from pydantic import BaseModel, Field
from .atmospheric_metadata import AtmosphericMetadata


class AtmosphericLevel(BaseModel):
    """Single vertical atmospheric level in SI units. Missing observations remain None."""

    altitude_m: float = Field(..., description="Geometric altitude above MSL [m]")
    geopotential_altitude_m: Optional[float] = Field(default=None, description="Geopotential height [m]")
    temperature_k: Optional[float] = Field(default=None, gt=0.0, description="Air temperature [K]")
    pressure_pa: Optional[float] = Field(default=None, ge=0.0, description="Static pressure [Pa]")
    density_kg_m3: Optional[float] = Field(default=None, ge=0.0, description="Air density [kg/m^3]")
    relative_humidity_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    wind_u_m_s: Optional[float] = Field(default=None, description="Eastward wind (+East) [m/s]")
    wind_v_m_s: Optional[float] = Field(default=None, description="Northward wind (+North) [m/s]")
    wind_w_m_s: Optional[float] = Field(default=None, description="Vertical wind (+Up) [m/s]")
    quality_flag: str = "VALID"


class AtmosphericProfile(BaseModel):
    """Validated vertical atmospheric profile with provenance metadata."""

    profile_id: str
    metadata: AtmosphericMetadata
    levels: List[AtmosphericLevel]
    min_altitude_m: float
    max_altitude_m: float
    missing_fields_summary: List[str] = Field(default_factory=list)
    interpolation_method: str = "LINEAR_WITH_LOG_PRESSURE"
