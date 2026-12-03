"""Flight scenario configuration dataclass."""
from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class FlightScenario:
    """Single deterministic scenario specification for physics-engine execution."""

    dataset_id: str
    scenario_id: str
    scenario_seed: int
    scenario_category: str
    mission_type: str
    vehicle_name: str
    latitude_deg: float
    longitude_deg: float
    launch_altitude_m: float
    launch_azimuth_deg: float
    launch_elevation_deg: float
    payload_mass_kg: float
    duration_s: float
    sample_dt_s: float
    integrator: str
    rtol: float
    atol: float
    environment_provider: str
    wind_u_m_s: float = 0.0
    wind_v_m_s: float = 0.0
    parameter_notes: Dict[str, Any] = field(default_factory=dict)
