"""Extract typed FlightDatasetSamples from physics SimulationResult."""
from typing import List
import numpy as np
from services.physics_engine.simulation import SimulationResult
from ..schemas.flight_sample import FlightDatasetSample
from .flight_scenario import FlightScenario


def extract_flight_samples(
    scenario: FlightScenario,
    sim_result: SimulationResult,
    initial_propellant_kg: float = 14200.0,
) -> List[FlightDatasetSample]:
    """Convert physics samples into schema-compliant FlightDatasetSample records."""
    samples: List[FlightDatasetSample] = []
    for idx, s in enumerate(sim_result.samples):
        r = s["r_eci_m"]
        v = s["v_eci_m_s"]
        a = s["a_eci_m_s2"]
        q = s["q_body_to_eci"]
        w = s["omega_body_rad_s"]

        # Radial outward speed (vertical_speed) and orthogonal tangential speed (horizontal_speed)
        r_vec = np.array(r, dtype=np.float64)
        v_vec = np.array(v, dtype=np.float64)
        r_hat = r_vec / max(1.0, float(np.linalg.norm(r_vec)))
        v_vert = float(np.dot(v_vec, r_hat))
        v_horiz = float(np.linalg.norm(v_vec - v_vert * r_hat))
        prop_rem = float(s["propellant_remaining_kg"])

        samples.append(
            FlightDatasetSample(
                dataset_id=scenario.dataset_id,
                scenario_id=scenario.scenario_id,
                simulation_id=sim_result.simulation_id,
                sample_index=idx,
                simulation_time=float(s["t_s"]),
                mission_type=scenario.mission_type,
                vehicle_id=scenario.vehicle_name,
                scenario_category=scenario.scenario_category,
                position_x=float(r[0]),
                position_y=float(r[1]),
                position_z=float(r[2]),
                velocity_x=float(v[0]),
                velocity_y=float(v[1]),
                velocity_z=float(v[2]),
                acceleration_x=float(a[0]),
                acceleration_y=float(a[1]),
                acceleration_z=float(a[2]),
                quaternion_w=float(q[0]),
                quaternion_x=float(q[1]),
                quaternion_y=float(q[2]),
                quaternion_z=float(q[3]),
                angular_velocity_p=float(w[0]),
                angular_velocity_q=float(w[1]),
                angular_velocity_r=float(w[2]),
                total_mass=float(s["mass_kg"]),
                propellant_mass=prop_rem,
                flight_phase=str(s["flight_phase"]),
                thrust=float(s["thrust_n"]),
                engine_active=float(s["thrust_n"]) > 0.0,
                drag_force=float(s["drag_n"]),
                dynamic_pressure=float(s["dynamic_pressure_pa"]),
                air_relative_velocity=float(s["speed_m_s"]),
                altitude=float(s["altitude_m"]),
                temperature=float(s["temperature_k"]),
                pressure=float(s.get("pressure_pa") or 0.0),
                density=float(s["density_kg_m3"]),
                wind_u=float(s.get("wind_u_m_s") or 0.0),
                wind_v=float(s.get("wind_v_m_s") or 0.0),
                wind_w=float(s.get("wind_w_m_s") or 0.0),
                environment_provider=str(s.get("atmospheric_provider") or "US_STANDARD_1976"),
                integrator=scenario.integrator,
                relative_tolerance=scenario.rtol,
                absolute_tolerance=scenario.atol,
                scenario_seed=scenario.scenario_seed,
                simulation_status=sim_result.status,
                vertical_speed=round(v_vert, 4),
                horizontal_speed=round(v_horiz, 4),
                propellant_fraction=round(max(0.0, min(1.0, prop_rem / max(1.0, initial_propellant_kg))), 6),
            )
        )
    return samples
