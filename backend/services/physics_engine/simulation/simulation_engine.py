"""Central 6-DOF simulation engine."""
from datetime import datetime, timezone
import uuid
from typing import List
import numpy as np

from ..core.constants import OMEGA_EARTH_RAD_S
from ..core.transformations import (
    ecef_to_geodetic,
    eci_to_ecef,
    geodetic_to_ecef,
    launch_attitude_quaternion,
    quat_normalize,
    quat_to_euler_zyx,
    quat_to_rot_matrix,
)
from ..dynamics.six_dof import assemble_six_dof_derivatives
from ..environment.environment_state import EnvironmentConfig, evaluate_environment
from ..forces.aerodynamic import compute_aerodynamic_forces_moments
from ..forces.gravity import compute_gravity_acceleration_eci
from ..forces.propulsion import evaluate_stage_propulsion
from ..integration.numerical_integrator import IntegratorSettings, integrate_ode
from ..integration.simulation_events import make_ground_impact_event
from ..vehicle.mass_properties import validate_inertia_tensor
from ..vehicle.vehicle_parameters import VehicleParameters
from .simulation_config import MissionLaunchConfig, SolverConfig
from .simulation_result import SimulationResult


def run_simulation(
    mission_config: MissionLaunchConfig,
    vehicle_config: VehicleParameters,
    environment_config: EnvironmentConfig,
    simulation_config: SolverConfig,
) -> SimulationResult:
    """Execute a complete 6-DOF rigid-body trajectory simulation."""
    sim_id = str(uuid.uuid4())
    start_utc = datetime.now(timezone.utc).isoformat()
    warnings: List[str] = []

    if not vehicle_config.operational_vehicle or "SYNTHETIC" in vehicle_config.parameter_source.upper():
        warnings.append(
            f"Vehicle '{vehicle_config.name}' uses {vehicle_config.parameter_source} parameters "
            "(non-operational, not flight-certified)."
        )

    r0_ecef = geodetic_to_ecef(
        mission_config.latitude_deg,
        mission_config.longitude_deg,
        mission_config.launch_altitude_m,
    )
    r0_eci = r0_ecef.copy()
    v0_eci = np.cross(np.array([0.0, 0.0, OMEGA_EARTH_RAD_S], dtype=np.float64), r0_eci)
    q0 = launch_attitude_quaternion(
        mission_config.latitude_deg,
        mission_config.longitude_deg,
        mission_config.launch_azimuth_deg,
        mission_config.launch_elevation_deg,
        t_s=0.0,
    )
    omega0 = np.zeros(3, dtype=np.float64)
    y0 = np.concatenate((r0_eci, v0_eci, q0, omega0))

    def rhs(t: float, y: np.ndarray) -> np.ndarray:
        r_eci = y[0:3]
        v_eci = y[3:6]
        q = quat_normalize(y[6:10])
        omega = y[10:13]

        r_ecef = eci_to_ecef(r_eci, t)
        lat_deg, lon_deg, alt_m = ecef_to_geodetic(r_ecef)
        env = evaluate_environment(alt_m, environment_config, lat_deg=lat_deg, lon_deg=lon_deg, t_s=t)

        prop = evaluate_stage_propulsion(
            t, vehicle_config.stages, vehicle_config.payload_mass_kg, env.pressure_pa
        )
        validate_inertia_tensor(prop.inertia_tensor_kg_m2)

        r_ib = quat_to_rot_matrix(q)
        f_aero_body, m_aero_body, _, _, _ = compute_aerodynamic_forces_moments(
            r_eci,
            v_eci,
            r_ib,
            omega,
            env.density_kg_m3,
            env.speed_of_sound_m_s,
            vehicle_config.aerodynamics,
            env.wind_eci_m_s,
        )

        f_prop_eci = r_ib @ prop.thrust_body_n
        f_aero_eci = r_ib @ f_aero_body
        f_grav_eci = prop.total_mass_kg * compute_gravity_acceleration_eci(
            r_eci, model=environment_config.gravity_model
        )
        f_total_eci = f_grav_eci + f_prop_eci + f_aero_eci

        return assemble_six_dof_derivatives(
            v_eci_m_s=v_eci,
            f_total_eci_n=f_total_eci,
            total_mass_kg=prop.total_mass_kg,
            q_body_to_eci=q,
            omega_body_rad_s=omega,
            inertia_tensor_kg_m2=prop.inertia_tensor_kg_m2,
            m_total_body_nm=m_aero_body,
        )

    t_eval = np.arange(0.0, simulation_config.duration_s + 1e-9, simulation_config.sample_dt_s)
    settings = IntegratorSettings(
        method=simulation_config.integrator,
        rtol=simulation_config.rtol,
        atol=simulation_config.atol,
        first_step=simulation_config.first_step_s,
        max_step=simulation_config.max_step_s,
    )
    sol = integrate_ode(
        rhs,
        (0.0, simulation_config.duration_s),
        y0,
        t_eval,
        settings,
        events=[make_ground_impact_event()],
    )

    samples: List[dict] = []
    events: List[dict] = [{"time_s": 0.0, "event_type": "LIFTOFF", "description": "Simulation start at launch pad."}]
    prev_phase = ""
    max_alt_m = -1e9
    max_vel_m_s = 0.0
    max_q_pa = 0.0
    max_mach = 0.0

    for idx in range(sol.t.shape[0]):
        t = float(sol.t[idx])
        r_eci = sol.y[0:3, idx]
        v_eci = sol.y[3:6, idx]
        q = quat_normalize(sol.y[6:10, idx])
        omega = sol.y[10:13, idx]

        r_ecef = eci_to_ecef(r_eci, t)
        lat_deg, lon_deg, alt_m = ecef_to_geodetic(r_ecef)
        env = evaluate_environment(alt_m, environment_config, lat_deg=lat_deg, lon_deg=lon_deg, t_s=t)
        prop = evaluate_stage_propulsion(
            t, vehicle_config.stages, vehicle_config.payload_mass_kg, env.pressure_pa
        )
        r_ib = quat_to_rot_matrix(q)
        f_aero_body, _, q_dyn, mach, drag_n = compute_aerodynamic_forces_moments(
            r_eci,
            v_eci,
            r_ib,
            omega,
            env.density_kg_m3,
            env.speed_of_sound_m_s,
            vehicle_config.aerodynamics,
            env.wind_eci_m_s,
        )

        f_prop_eci = r_ib @ prop.thrust_body_n
        f_aero_eci = r_ib @ f_aero_body
        f_grav_eci = prop.total_mass_kg * compute_gravity_acceleration_eci(
            r_eci, model=environment_config.gravity_model
        )
        acc_eci = (f_grav_eci + f_prop_eci + f_aero_eci) / prop.total_mass_kg

        v_rel_eci = v_eci - np.cross(np.array([0.0, 0.0, OMEGA_EARTH_RAD_S]), r_eci)
        speed_m_s = float(np.linalg.norm(v_rel_eci))
        roll_deg, pitch_deg, yaw_deg = quat_to_euler_zyx(q)

        if prev_phase and prop.flight_phase != prev_phase:
            events.append(
                {
                    "time_s": round(t, 3),
                    "event_type": "PHASE_TRANSITION",
                    "description": f"{prev_phase} -> {prop.flight_phase}",
                }
            )
        prev_phase = prop.flight_phase

        max_alt_m = max(max_alt_m, alt_m)
        max_vel_m_s = max(max_vel_m_s, speed_m_s)
        max_q_pa = max(max_q_pa, q_dyn)
        max_mach = max(max_mach, mach)

        samples.append(
            {
                "t_s": round(t, 3),
                "lat_deg": round(lat_deg, 6),
                "lon_deg": round(lon_deg, 6),
                "altitude_m": round(alt_m, 2),
                "r_eci_m": [round(float(x), 2) for x in r_eci],
                "v_eci_m_s": [round(float(x), 3) for x in v_eci],
                "a_eci_m_s2": [round(float(x), 4) for x in acc_eci],
                "q_body_to_eci": [round(float(x), 6) for x in q],
                "omega_body_rad_s": [round(float(x), 6) for x in omega],
                "speed_m_s": round(speed_m_s, 2),
                "mach": round(mach, 3),
                "dynamic_pressure_pa": round(q_dyn, 2),
                "thrust_n": round(float(np.linalg.norm(prop.thrust_body_n)), 2),
                "drag_n": round(drag_n, 2),
                "f_gravity_eci_n": [round(float(x), 2) for x in f_grav_eci],
                "f_propulsion_eci_n": [round(float(x), 2) for x in f_prop_eci],
                "f_aerodynamic_eci_n": [round(float(x), 2) for x in f_aero_eci],
                "mass_kg": round(prop.total_mass_kg, 2),
                "propellant_remaining_kg": round(prop.propellant_remaining_kg, 2),
                "roll_deg": round(roll_deg, 2),
                "pitch_deg": round(pitch_deg, 2),
                "yaw_deg": round(yaw_deg, 2),
                "temperature_k": round(env.temperature_k, 2),
                "pressure_pa": round(env.pressure_pa, 2),
                "density_kg_m3": env.density_kg_m3,
                "wind_u_m_s": round(env.wind_u_m_s, 3),
                "wind_v_m_s": round(env.wind_v_m_s, 3),
                "wind_w_m_s": round(env.wind_w_m_s, 3),
                "atmospheric_provider": env.provider_name,
                "environment_quality_flag": env.quality_flag,
                "flight_phase": prop.flight_phase,
            }
        )

    terminated_by_ground = len(sol.t_events) > 0 and len(sol.t_events[0]) > 0
    if terminated_by_ground:
        t_imp = float(sol.t_events[0][0])
        events.append({"time_s": round(t_imp, 3), "event_type": "GROUND_IMPACT", "description": "Altitude <= 0 m."})

    end_utc = datetime.now(timezone.utc).isoformat()
    total_burn_s = sum(s.burn_duration_s for s in vehicle_config.stages)

    return SimulationResult(
        simulation_id=sim_id,
        status="COMPLETED",
        start_time_utc=start_utc,
        end_time_utc=end_utc,
        data_category="PHYSICS_SIMULATED",
        vehicle_name=vehicle_config.name,
        solver_info={
            "integrator": simulation_config.integrator,
            "rtol": simulation_config.rtol,
            "atol": simulation_config.atol,
            "max_step_s": simulation_config.max_step_s,
            "sample_dt_s": simulation_config.sample_dt_s,
            "nfev": int(sol.nfev),
            "terminated_by_ground_impact": terminated_by_ground,
        },
        summary={
            "apogee_km": round(max_alt_m / 1000.0, 3),
            "max_velocity_m_s": round(max_vel_m_s, 2),
            "max_dynamic_pressure_kpa": round(max_q_pa / 1000.0, 3),
            "max_mach": round(max_mach, 2),
            "total_burn_duration_s": round(total_burn_s, 2),
            "simulated_duration_s": round(float(sol.t[-1]), 2),
            "sample_count": len(samples),
        },
        events=events,
        warnings=warnings,
        samples=samples,
    )
