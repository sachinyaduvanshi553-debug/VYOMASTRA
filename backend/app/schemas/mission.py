"""Mission configuration Pydantic schemas."""
from datetime import datetime
from typing import Any, Dict, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict

MissionType = Literal[
    "LEO",
    "SSO",
    "Polar orbit",
    "GTO",
    "GEO",
    "Lunar transfer",
    "Interplanetary",
    "Custom",
]

SimulationMode = Literal["3-DOF", "6-DOF"]


class MissionBase(BaseModel):
    mission_identifier: str = Field(..., min_length=2, max_length=64, examples=["VYM-001"])
    name: str = Field(..., min_length=2, max_length=200, examples=["SRIHARIKOTA LEO TEST-1"])
    mission_type: MissionType = "LEO"
    vehicle_id: Optional[str] = None
    vehicle_name: str = Field(..., min_length=1, max_length=120, examples=["PSLV"])

    launch_site_name: str = Field(..., min_length=1, max_length=150, examples=["Satish Dhawan Space Centre (SDSC)"])
    latitude_deg: float = Field(..., ge=-90.0, le=90.0, examples=[13.7199])
    longitude_deg: float = Field(..., ge=-180.0, le=180.0, examples=[80.2304])
    launch_altitude_m: float = Field(default=10.0, ge=-500.0, le=10000.0)
    launch_azimuth_deg: float = Field(default=102.0, ge=0.0, le=360.0)
    launch_datetime_utc: str = Field(..., min_length=4, max_length=64, examples=["2026-12-15T04:30:00Z"])

    target_orbit_type: str = Field(default="LEO", min_length=1, max_length=50)
    target_altitude_km: Optional[float] = Field(default=450.0, ge=80.0, le=500000.0)
    target_inclination_deg: Optional[float] = Field(default=45.0, ge=0.0, le=180.0)
    target_eccentricity: Optional[float] = Field(default=0.0, ge=0.0, lt=1.0)
    payload_mass_kg: float = Field(..., gt=0.0, le=200000.0, examples=[1200.0])

    simulation_duration_s: float = Field(default=600.0, gt=0.0, le=86400.0)
    simulation_mode: SimulationMode = "6-DOF"
    atmospheric_model: str = Field(default="US_STANDARD_1976", max_length=64)
    integrator: str = Field(default="RK45", max_length=32)

    notes: Optional[str] = None
    extra_config: Optional[Dict[str, Any]] = None


class MissionCreate(MissionBase):
    pass


class MissionUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    mission_type: Optional[MissionType] = None
    vehicle_id: Optional[str] = None
    vehicle_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    launch_site_name: Optional[str] = None
    latitude_deg: Optional[float] = Field(default=None, ge=-90.0, le=90.0)
    longitude_deg: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    launch_altitude_m: Optional[float] = Field(default=None, ge=-500.0, le=10000.0)
    launch_azimuth_deg: Optional[float] = Field(default=None, ge=0.0, le=360.0)
    launch_datetime_utc: Optional[str] = None
    target_orbit_type: Optional[str] = None
    target_altitude_km: Optional[float] = Field(default=None, ge=80.0, le=500000.0)
    target_inclination_deg: Optional[float] = Field(default=None, ge=0.0, le=180.0)
    target_eccentricity: Optional[float] = Field(default=None, ge=0.0, lt=1.0)
    payload_mass_kg: Optional[float] = Field(default=None, gt=0.0, le=200000.0)
    simulation_duration_s: Optional[float] = Field(default=None, gt=0.0, le=86400.0)
    simulation_mode: Optional[SimulationMode] = None
    atmospheric_model: Optional[str] = None
    integrator: Optional[str] = None
    notes: Optional[str] = None
    extra_config: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class MissionResponse(MissionBase):
    id: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
