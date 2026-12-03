"""Dataset time-series sample schema (SI units, ECI translational & Body rotational)."""
from typing import Optional
from pydantic import BaseModel


class FlightDatasetSample(BaseModel):
    """Single physics-simulated sample stored in trajectory dataset Parquet splits."""

    # Identification
    dataset_id: str
    scenario_id: str
    simulation_id: str
    sample_index: int
    simulation_time: float
    mission_type: str
    vehicle_id: str
    scenario_category: str

    # Position & Velocity & Acceleration (ECI [m, m/s, m/s^2])
    coordinate_frame: str = "ECI"
    position_x: float
    position_y: float
    position_z: float
    velocity_x: float
    velocity_y: float
    velocity_z: float
    acceleration_x: float
    acceleration_y: float
    acceleration_z: float

    # Attitude (Body-to-ECI scalar-first quaternion) & Angular Velocity (Body [rad/s])
    quaternion_w: float
    quaternion_x: float
    quaternion_y: float
    quaternion_z: float
    angular_velocity_p: float
    angular_velocity_q: float
    angular_velocity_r: float

    # Vehicle & Propulsion
    total_mass: float
    propellant_mass: float
    flight_phase: str
    thrust: float
    engine_active: bool

    # Aerodynamics
    drag_force: float
    normal_force: float = 0.0
    dynamic_pressure: float
    air_relative_velocity: float

    # Atmosphere
    altitude: float
    temperature: float
    pressure: float
    density: float
    wind_u: float
    wind_v: float
    wind_w: float
    environment_provider: str

    # Simulation Metadata
    integrator: str
    relative_tolerance: float
    absolute_tolerance: float
    scenario_seed: int
    simulation_status: str = "COMPLETED"

    # Engineered Features (derived strictly from current/past state — no future leakage)
    vertical_speed: Optional[float] = None
    horizontal_speed: Optional[float] = None
    propellant_fraction: Optional[float] = None
