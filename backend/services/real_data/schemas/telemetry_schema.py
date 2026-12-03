"""Common real-world rocket telemetry schema (SI units, all optional fields nullable)."""
from typing import Optional
from pydantic import BaseModel
from .provenance_schema import ProvenanceClass


class RealTelemetrySample(BaseModel):
    flight_id: str
    vehicle_name: str
    launch_provider: str
    launch_date: Optional[str] = None
    elapsed_time_s: float
    altitude_m: Optional[float] = None
    velocity_m_s: Optional[float] = None
    vertical_velocity_m_s: Optional[float] = None
    acceleration_m_s2: Optional[float] = None
    latitude_deg: Optional[float] = None
    longitude_deg: Optional[float] = None
    flight_stage: Optional[str] = None
    dynamic_pressure_pa: Optional[float] = None
    source_name: str
    provenance_class: ProvenanceClass
    measurement_method: str
    measurement_uncertainty: Optional[str] = None
    observation_quality: str = "VERIFIED"
    original_timestamp: Optional[str] = None
