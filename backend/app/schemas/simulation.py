"""Simulation execution request and response schemas."""
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class SimulationRunRequest(BaseModel):
    mission_id: Optional[str] = None
    vehicle_id: Optional[str] = None
    vehicle_name: Optional[str] = None

    latitude_deg: float = Field(default=13.7199, ge=-90.0, le=90.0)
    longitude_deg: float = Field(default=80.2304, ge=-180.0, le=180.0)
    launch_altitude_m: float = Field(default=10.0, ge=-500.0, le=10000.0)
    launch_azimuth_deg: float = Field(default=102.0, ge=0.0, le=360.0)
    launch_elevation_deg: float = Field(default=87.0, ge=5.0, le=90.0)

    payload_mass_kg: float = Field(default=150.0, gt=0.0, le=50000.0)
    duration_s: float = Field(default=300.0, gt=1.0, le=3600.0)
    integrator: Literal["RK45", "DOP853"] = "RK45"
    rtol: float = Field(default=1e-6, gt=1e-12, le=1e-2)
    atol: float = Field(default=1e-8, gt=1e-14, le=1e-3)
    sample_dt_s: float = Field(default=1.0, ge=0.1, le=10.0)
    include_j2: bool = True
    environment_provider: str = "us76"
    environment_profile_id: Optional[str] = None


class TrajectorySample(BaseModel):
    t_s: float
    lat_deg: float
    lon_deg: float
    altitude_m: float
    r_eci_m: Optional[List[float]] = None
    v_eci_m_s: Optional[List[float]] = None
    a_eci_m_s2: Optional[List[float]] = None
    q_body_to_eci: Optional[List[float]] = None
    omega_body_rad_s: Optional[List[float]] = None
    speed_m_s: float
    mach: float
    dynamic_pressure_pa: float
    thrust_n: float
    drag_n: float
    f_gravity_eci_n: Optional[List[float]] = None
    f_propulsion_eci_n: Optional[List[float]] = None
    f_aerodynamic_eci_n: Optional[List[float]] = None
    mass_kg: float
    propellant_remaining_kg: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    temperature_k: float
    pressure_pa: Optional[float] = None
    density_kg_m3: float
    wind_u_m_s: Optional[float] = None
    wind_v_m_s: Optional[float] = None
    wind_w_m_s: Optional[float] = None
    atmospheric_provider: Optional[str] = None
    environment_quality_flag: Optional[str] = None
    flight_phase: str


class SimulationSummary(BaseModel):
    apogee_km: float
    max_velocity_m_s: float
    max_dynamic_pressure_kpa: float
    max_mach: float
    total_burn_duration_s: float
    simulated_duration_s: float
    sample_count: int


class SimulationRunResponse(BaseModel):
    data_category: str
    vehicle_name: str
    integrator: str
    terminated_by_ground_impact: bool
    summary: SimulationSummary
    samples: List[TrajectorySample]


class SimulationMetadataResponse(BaseModel):
    simulation_id: str
    status: str
    start_time_utc: str
    end_time_utc: str
    data_category: str
    vehicle_name: str
    solver_info: Dict[str, Any]
    summary: SimulationSummary
    events: List[Dict[str, Any]]
    warnings: List[str]


class SimulationResultsResponse(SimulationMetadataResponse):
    samples: List[TrajectorySample]


class SimulationValidationResponse(BaseModel):
    simulation_id: str
    valid: bool
    checks: Dict[str, bool]
    metrics: Dict[str, Any]
    errors: List[str]
