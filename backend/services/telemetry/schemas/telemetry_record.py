"""Unified Telemetry Record Schema (SI units)."""
from typing import Optional
from pydantic import BaseModel


class TelemetryRecord(BaseModel):
    """Single timestamped telemetry sample derived from 6-DOF physics state."""

    # Identification
    simulation_id: str
    mission_id: Optional[str] = None
    vehicle_id: Optional[str] = None
    sequence_number: int
    simulation_time_s: float
    wall_time_utc: str

    # Geodetic & Translational State (ECI [m, m/s, m/s^2])
    lat_deg: float
    lon_deg: float
    altitude_m: float
    pos_x_m: Optional[float] = None
    pos_y_m: Optional[float] = None
    pos_z_m: Optional[float] = None
    vel_x_m_s: Optional[float] = None
    vel_y_m_s: Optional[float] = None
    vel_z_m_s: Optional[float] = None
    acc_x_m_s2: Optional[float] = None
    acc_y_m_s2: Optional[float] = None
    acc_z_m_s2: Optional[float] = None
    speed_m_s: float
    mach: float

    # Rotational State
    quat_w: Optional[float] = None
    quat_x: Optional[float] = None
    quat_y: Optional[float] = None
    quat_z: Optional[float] = None
    omega_p_rad_s: Optional[float] = None
    omega_q_rad_s: Optional[float] = None
    omega_r_rad_s: Optional[float] = None
    roll_deg: float
    pitch_deg: float
    yaw_deg: float

    # Vehicle & Forces
    total_mass_kg: float
    propellant_remaining_kg: float
    flight_phase: str
    thrust_n: float
    drag_n: float
    grav_x_n: Optional[float] = None
    grav_y_n: Optional[float] = None
    grav_z_n: Optional[float] = None
    prop_x_n: Optional[float] = None
    prop_y_n: Optional[float] = None
    prop_z_n: Optional[float] = None
    aero_x_n: Optional[float] = None
    aero_y_n: Optional[float] = None
    aero_z_n: Optional[float] = None

    # Atmospheric State
    temperature_k: Optional[float] = None
    pressure_pa: Optional[float] = None
    density_kg_m3: Optional[float] = None
    wind_u_m_s: Optional[float] = None
    wind_v_m_s: Optional[float] = None
    wind_w_m_s: Optional[float] = None
    dynamic_pressure_pa: float
    atmospheric_provider: str = "US_STANDARD_1976"
    environment_quality_flag: str = "ANALYTICAL_US76"
