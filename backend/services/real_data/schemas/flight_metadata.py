"""Real-world flight metadata schema."""
from typing import Optional
from pydantic import BaseModel
from .provenance_schema import ProvenanceClass


class RealFlightMetadata(BaseModel):
    flight_id: str
    vehicle_name: str
    launch_provider: str
    launch_date: Optional[str] = None
    source_name: str
    provenance_class: ProvenanceClass
    measured_apogee_m: Optional[float] = None
    simulator_predicted_apogee_m: Optional[float] = None
    sample_count: int = 0
    duration_s: float = 0.0
    license: str
