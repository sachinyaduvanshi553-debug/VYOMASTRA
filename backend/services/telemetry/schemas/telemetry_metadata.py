"""Telemetry Simulation Metadata Schema."""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TelemetryMetadata(BaseModel):
    """Metadata manifest stored alongside Parquet telemetry files."""

    simulation_id: str
    mission_id: Optional[str] = None
    vehicle_id: Optional[str] = None
    vehicle_name: str
    status: str
    start_time_utc: str
    end_time_utc: str
    data_category: str = "PHYSICS_SIMULATED"
    integrator: str
    solver_info: Dict[str, Any] = Field(default_factory=dict)
    environment_model: str = "US_STANDARD_1976"
    summary: Dict[str, Any] = Field(default_factory=dict)
    events: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    record_count: int = 0
    parquet_path: Optional[str] = None
    compression: str = "snappy"
    units: Dict[str, str] = Field(
        default_factory=lambda: {
            "simulation_time_s": "s",
            "position": "m (ECI)",
            "velocity": "m/s (ECI)",
            "acceleration": "m/s^2 (ECI)",
            "angular_velocity": "rad/s (Body)",
            "mass": "kg",
            "forces": "N (ECI)",
            "temperature_k": "K",
            "pressure_pa": "Pa",
            "density_kg_m3": "kg/m^3",
            "wind": "m/s (Local ENU)",
            "dynamic_pressure_pa": "Pa",
        }
    )
