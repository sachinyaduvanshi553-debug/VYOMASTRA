"""Simulation and mission configuration dataclasses."""
from dataclasses import dataclass
from typing import Literal, Optional


@dataclass
class MissionLaunchConfig:
    latitude_deg: float = 13.7199
    longitude_deg: float = 80.2304
    launch_altitude_m: float = 10.0
    launch_azimuth_deg: float = 102.0
    launch_elevation_deg: float = 86.0
    mission_id: Optional[str] = None


@dataclass
class SolverConfig:
    duration_s: float = 260.0
    integrator: Literal["RK45", "DOP853"] = "RK45"
    rtol: float = 1e-6
    atol: float = 1e-8
    first_step_s: Optional[float] = None
    max_step_s: float = 10.0
    sample_dt_s: float = 2.0
