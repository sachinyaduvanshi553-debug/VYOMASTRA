"""Authoritative 6-DOF Rigid-Body Rocket Trajectory Solver (SI units).

State vector X (13 elements):
  X[0:3]   = r_eci [m]      (ECI position)
  X[3:6]   = v_eci [m/s]    (ECI linear velocity)
  X[6:10]  = q [qw,qx,qy,qz] (Body-to-ECI unit quaternion)
  X[10:13] = omega [rad/s]  (Body angular velocity [p, q, r])
"""
from dataclasses import dataclass
from typing import Any, Dict, List, Literal
import numpy as np
from scipy.integrate import solve_ivp

from .aerodynamics import AeroConfig, compute_aerodynamics_body
from .atmosphere import us_standard_atmosphere_1976
from .frames import (
    OMEGA_EARTH,
    ecef_to_geodetic,
    eci_to_ecef,
    geodetic_to_ecef,
    launch_attitude_quaternion,
    quat_derivative,
    quat_normalize,
    quat_to_euler_zyx,
    quat_to_rot_matrix,
)
from .gravity import gravity_eci
from .propulsion import StageSpec, evaluate_propulsion


@dataclass
class SimulationConfig:
    """Input configuration for a 6-DOF trajectory simulation."""

    latitude_deg: float
    longitude_deg: float
    launch_altitude_m: float
    launch_azimuth_deg: float
    launch_elevation_deg: float = 87.0
    payload_mass_kg: float = 150.0
    duration_s: float = 300.0
    integrator: Literal["RK45", "DOP853"] = "RK45"
    rtol: float = 1e-6
    atol: float = 1e-8
    sample_dt_s: float = 1.0
    include_j2: bool = True


def run_6dof_simulation(
    sim_cfg: SimulationConfig,
    stages: List[StageSpec],
    aero_cfg: AeroConfig,
) -> Dict[str, Any]:
    """Execute a 6-DOF rigid-body trajectory simulation and return validated outputs."""
    # Initial ECEF -> ECI at t = 0
    r0_ecef = geodetic_to_ecef(
        sim_cfg.latitude_deg, sim_cfg.longitude_deg, sim_cfg.launch_altitude_m
    )
    r0_eci = r0_ecef.copy()
    # Initial inertial velocity due to Earth's rotation at launch pad
    v0_eci = np.cross(np.array([0.0, 0.0, OMEGA_EARTH], dtype=np.float64), r0_eci)
    q0 = launch_attitude_quaternion(
        sim_cfg.latitude_deg,
        sim_cfg.longitude_deg,
        sim_cfg.launch_azimuth_deg,
        sim_cfg.launch_elevation_deg,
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
        _, _, alt_m = ecef_to_geodetic(r_ecef)
        _, p_atm, rho, a_sound = us_standard_atmosphere_1976(alt_m)

        prop = evaluate_propulsion(t, stages, sim_cfg.payload_mass_kg, p_atm)
        r_ib = quat_to_rot_matrix(q)

        f_thrust_body = np.array([prop.thrust_n, 0.0, 0.0], dtype=np.float64)
        f_aero_body, m_aero_body, _, _, _ = compute_aerodynamics_body(
            r_eci, v_eci, r_ib, omega, rho, a_sound, aero_cfg
        )

        f_total_eci = r_ib @ (f_thrust_body + f_aero_body)
        acc_eci = (f_total_eci / prop.total_mass_kg) + gravity_eci(
            r_eci, include_j2=sim_cfg.include_j2
        )

        # Euler rotational dynamics: I * domega/dt = M - omega x (I * omega)
        inertia = prop.inertia_diag_kg_m2
        i_omega = inertia * omega
        domega_dt = (m_aero_body - np.cross(omega, i_omega)) / inertia

        # Quaternion kinematics with Baumgarte-style norm stabilization
        dq_dt = quat_derivative(q, omega) + 0.5 * (1.0 - float(np.dot(y[6:10], y[6:10]))) * y[6:10]

        return np.concatenate((v_eci, acc_eci, dq_dt, domega_dt))

    def ground_impact_event(t: float, y: np.ndarray) -> float:
        if t < 5.0:
            return 100.0
        r_ecef = eci_to_ecef(y[0:3], t)
        _, _, alt_m = ecef_to_geodetic(r_ecef)
        return alt_m

    ground_impact_event.terminal = True
    ground_impact_event.direction = -1

    t_eval = np.arange(0.0, sim_cfg.duration_s + 1e-9, sim_cfg.sample_dt_s)
    sol = solve_ivp(
        rhs,
        (0.0, sim_cfg.duration_s),
        y0,
        method=sim_cfg.integrator,
        t_eval=t_eval,
        events=[ground_impact_event],
        rtol=sim_cfg.rtol,
        atol=sim_cfg.atol,
    )

    if not sol.success:
        raise RuntimeError(f"6-DOF integration failed: {sol.message}")

    # Post-process trajectory samples
    samples: List[Dict[str, Any]] = []
    max_alt_m = -1e9
    max_vel_m_s = 0.0
    max_q_pa = 0.0
    max_mach = 0.0
    total_burn_s = sum(s.burn_duration_s for s in stages)

    for idx in range(sol.t.shape[0]):
        t = float(sol.t[idx])
        r_eci = sol.y[0:3, idx]
        v_eci = sol.y[3:6, idx]
        q = quat_normalize(sol.y[6:10, idx])
        omega = sol.y[10:13, idx]

        r_ecef = eci_to_ecef(r_eci, t)
        lat_deg, lon_deg, alt_m = ecef_to_geodetic(r_ecef)
        temp_k, p_atm, rho, a_sound = us_standard_atmosphere_1976(alt_m)
        prop = evaluate_propulsion(t, stages, sim_cfg.payload_mass_kg, p_atm)
        r_ib = quat_to_rot_matrix(q)
        _, _, q_dyn, mach, drag_n = compute_aerodynamics_body(
            r_eci, v_eci, r_ib, omega, rho, a_sound, aero_cfg
        )

        # Earth-relative speed
        v_rel_eci = v_eci - np.cross(np.array([0.0, 0.0, OMEGA_EARTH]), r_eci)
        speed_m_s = float(np.linalg.norm(v_rel_eci))
        roll_deg, pitch_deg, yaw_deg = quat_to_euler_zyx(q)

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
                "speed_m_s": round(speed_m_s, 2),
                "mach": round(mach, 3),
                "dynamic_pressure_pa": round(q_dyn, 2),
                "thrust_n": round(prop.thrust_n, 2),
                "drag_n": round(drag_n, 2),
                "mass_kg": round(prop.total_mass_kg, 2),
                "propellant_remaining_kg": round(prop.propellant_remaining_kg, 2),
                "roll_deg": round(roll_deg, 2),
                "pitch_deg": round(pitch_deg, 2),
                "yaw_deg": round(yaw_deg, 2),
                "temperature_k": round(temp_k, 2),
                "density_kg_m3": rho,
                "flight_phase": prop.flight_phase,
            }
        )

    terminated_by_ground = len(sol.t_events) > 0 and len(sol.t_events[0]) > 0

    return {
        "data_category": "PHYSICS_SIMULATED",
        "integrator": sim_cfg.integrator,
        "terminated_by_ground_impact": terminated_by_ground,
        "summary": {
            "apogee_km": round(max_alt_m / 1000.0, 3),
            "max_velocity_m_s": round(max_vel_m_s, 2),
            "max_dynamic_pressure_kpa": round(max_q_pa / 1000.0, 3),
            "max_mach": round(max_mach, 2),
            "total_burn_duration_s": round(total_burn_s, 2),
            "simulated_duration_s": round(float(sol.t[-1]), 2),
            "sample_count": len(samples),
        },
        "samples": samples,
    }
