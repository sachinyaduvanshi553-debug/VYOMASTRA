"""Execute FlightScenarios using the authoritative Phase 4/5 6-DOF physics engine."""
from datetime import datetime, timezone
from services.atmospheric_data.processing import build_validated_profile
from services.atmospheric_data.schemas import AtmosphericLevel, AtmosphericMetadata
from services.physics_engine.environment import EnvironmentConfig
from services.physics_engine.simulation import (
    MissionLaunchConfig,
    SimulationResult,
    SolverConfig,
    run_simulation,
)
from services.physics_engine.vehicle import get_vym_edu_1
from .flight_scenario import FlightScenario


def run_scenario_simulation(scenario: FlightScenario) -> SimulationResult:
    """Run authoritative 6-DOF simulation for a FlightScenario."""
    if "VYM-EDU-1" not in scenario.vehicle_name:
        raise ValueError(
            f"Unsupported vehicle '{scenario.vehicle_name}' for dataset generation. "
            "Only complete educational models (VYM-EDU-1) are permitted."
        )

    vehicle = get_vym_edu_1(payload_mass_kg=scenario.payload_mass_kg)
    mission = MissionLaunchConfig(
        latitude_deg=scenario.latitude_deg,
        longitude_deg=scenario.longitude_deg,
        launch_altitude_m=scenario.launch_altitude_m,
        launch_azimuth_deg=scenario.launch_azimuth_deg,
        launch_elevation_deg=scenario.launch_elevation_deg,
    )

    profile = None
    if abs(scenario.wind_u_m_s) > 0.0 or abs(scenario.wind_v_m_s) > 0.0:
        meta = AtmosphericMetadata(
            data_type="STANDARD_ATMOSPHERE",
            provider="Scenario Wind Profile (US76 Base)",
            dataset_identifier="scenario-wind",
            data_source="Synthetic Scenario Wind Overlay on US76",
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=scenario.latitude_deg,
            longitude_deg=scenario.longitude_deg,
        )
        profile = build_validated_profile(
            [
                AtmosphericLevel(
                    altitude_m=0.0,
                    temperature_k=288.15,
                    pressure_pa=101325.0,
                    wind_u_m_s=scenario.wind_u_m_s,
                    wind_v_m_s=scenario.wind_v_m_s,
                ),
                AtmosphericLevel(
                    altitude_m=50000.0,
                    temperature_k=270.65,
                    pressure_pa=79.78,
                    wind_u_m_s=scenario.wind_u_m_s,
                    wind_v_m_s=scenario.wind_v_m_s,
                ),
            ],
            meta,
        )

    env = EnvironmentConfig(
        atmosphere_model=scenario.environment_provider,
        gravity_model="CENTRAL_J2",
        atmospheric_profile=profile,
    )
    solver = SolverConfig(
        duration_s=scenario.duration_s,
        integrator=scenario.integrator,  # type: ignore[arg-type]
        rtol=scenario.rtol,
        atol=scenario.atol,
        sample_dt_s=scenario.sample_dt_s,
    )
    return run_simulation(mission, vehicle, env, solver)
