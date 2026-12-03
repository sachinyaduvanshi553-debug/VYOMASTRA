"""Convert physics SimulationResult samples into validated TelemetryRecord lists."""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from services.physics_engine.simulation.simulation_result import SimulationResult
from ..schemas.telemetry_metadata import TelemetryMetadata
from ..schemas.telemetry_record import TelemetryRecord


def build_telemetry_records(
    result: SimulationResult,
    mission_id: Optional[str] = None,
    vehicle_id: Optional[str] = None,
) -> List[TelemetryRecord]:
    """Build sequence-numbered TelemetryRecords from physics simulation samples."""
    wall_now = datetime.now(timezone.utc).isoformat()
    records: List[TelemetryRecord] = []

    for seq, s in enumerate(result.samples):
        r_eci = s.get("r_eci_m") or [None, None, None]
        v_eci = s.get("v_eci_m_s") or [None, None, None]
        a_eci = s.get("a_eci_m_s2") or [None, None, None]
        q = s.get("q_body_to_eci") or [None, None, None, None]
        omega = s.get("omega_body_rad_s") or [None, None, None]
        fg = s.get("f_gravity_eci_n") or [None, None, None]
        fp = s.get("f_propulsion_eci_n") or [None, None, None]
        fa = s.get("f_aerodynamic_eci_n") or [None, None, None]

        records.append(
            TelemetryRecord(
                simulation_id=result.simulation_id,
                mission_id=mission_id,
                vehicle_id=vehicle_id,
                sequence_number=seq,
                simulation_time_s=float(s["t_s"]),
                wall_time_utc=wall_now,
                lat_deg=float(s["lat_deg"]),
                lon_deg=float(s["lon_deg"]),
                altitude_m=float(s["altitude_m"]),
                pos_x_m=r_eci[0],
                pos_y_m=r_eci[1],
                pos_z_m=r_eci[2],
                vel_x_m_s=v_eci[0],
                vel_y_m_s=v_eci[1],
                vel_z_m_s=v_eci[2],
                acc_x_m_s2=a_eci[0],
                acc_y_m_s2=a_eci[1],
                acc_z_m_s2=a_eci[2],
                speed_m_s=float(s["speed_m_s"]),
                mach=float(s["mach"]),
                quat_w=q[0],
                quat_x=q[1],
                quat_y=q[2],
                quat_z=q[3],
                omega_p_rad_s=omega[0],
                omega_q_rad_s=omega[1],
                omega_r_rad_s=omega[2],
                roll_deg=float(s["roll_deg"]),
                pitch_deg=float(s["pitch_deg"]),
                yaw_deg=float(s["yaw_deg"]),
                total_mass_kg=float(s["mass_kg"]),
                propellant_remaining_kg=float(s["propellant_remaining_kg"]),
                flight_phase=str(s["flight_phase"]),
                thrust_n=float(s["thrust_n"]),
                drag_n=float(s["drag_n"]),
                grav_x_n=fg[0],
                grav_y_n=fg[1],
                grav_z_n=fg[2],
                prop_x_n=fp[0],
                prop_y_n=fp[1],
                prop_z_n=fp[2],
                aero_x_n=fa[0],
                aero_y_n=fa[1],
                aero_z_n=fa[2],
                temperature_k=s.get("temperature_k"),
                pressure_pa=s.get("pressure_pa"),
                density_kg_m3=s.get("density_kg_m3"),
                wind_u_m_s=s.get("wind_u_m_s"),
                wind_v_m_s=s.get("wind_v_m_s"),
                wind_w_m_s=s.get("wind_w_m_s"),
                dynamic_pressure_pa=float(s["dynamic_pressure_pa"]),
                atmospheric_provider=str(s.get("atmospheric_provider", "US_STANDARD_1976")),
                environment_quality_flag=str(s.get("environment_quality_flag", "ANALYTICAL_US76")),
            )
        )
    return records


def build_telemetry_metadata(
    result: SimulationResult,
    environment_model: str,
    mission_id: Optional[str] = None,
    vehicle_id: Optional[str] = None,
) -> TelemetryMetadata:
    return TelemetryMetadata(
        simulation_id=result.simulation_id,
        mission_id=mission_id,
        vehicle_id=vehicle_id,
        vehicle_name=result.vehicle_name,
        status=result.status,
        start_time_utc=result.start_time_utc,
        end_time_utc=result.end_time_utc,
        data_category=result.data_category,
        integrator=str(result.solver_info.get("integrator", "RK45")),
        solver_info=result.solver_info,
        environment_model=environment_model,
        summary=result.summary,
        events=result.events,
        warnings=result.warnings,
        record_count=len(result.samples),
    )


def records_to_api_samples(records: List[TelemetryRecord]) -> List[Dict[str, Any]]:
    """Convert persisted TelemetryRecords back to TrajectorySample-compatible API dicts."""
    out: List[Dict[str, Any]] = []
    for r in records:
        out.append(
            {
                "t_s": r.simulation_time_s,
                "lat_deg": r.lat_deg,
                "lon_deg": r.lon_deg,
                "altitude_m": r.altitude_m,
                "r_eci_m": [r.pos_x_m, r.pos_y_m, r.pos_z_m] if r.pos_x_m is not None else None,
                "v_eci_m_s": [r.vel_x_m_s, r.vel_y_m_s, r.vel_z_m_s] if r.vel_x_m_s is not None else None,
                "a_eci_m_s2": [r.acc_x_m_s2, r.acc_y_m_s2, r.acc_z_m_s2] if r.acc_x_m_s2 is not None else None,
                "q_body_to_eci": [r.quat_w, r.quat_x, r.quat_y, r.quat_z] if r.quat_w is not None else None,
                "omega_body_rad_s": (
                    [r.omega_p_rad_s, r.omega_q_rad_s, r.omega_r_rad_s]
                    if r.omega_p_rad_s is not None
                    else None
                ),
                "speed_m_s": r.speed_m_s,
                "mach": r.mach,
                "dynamic_pressure_pa": r.dynamic_pressure_pa,
                "thrust_n": r.thrust_n,
                "drag_n": r.drag_n,
                "f_gravity_eci_n": [r.grav_x_n, r.grav_y_n, r.grav_z_n] if r.grav_x_n is not None else None,
                "f_propulsion_eci_n": [r.prop_x_n, r.prop_y_n, r.prop_z_n] if r.prop_x_n is not None else None,
                "f_aerodynamic_eci_n": [r.aero_x_n, r.aero_y_n, r.aero_z_n] if r.aero_x_n is not None else None,
                "mass_kg": r.total_mass_kg,
                "propellant_remaining_kg": r.propellant_remaining_kg,
                "roll_deg": r.roll_deg,
                "pitch_deg": r.pitch_deg,
                "yaw_deg": r.yaw_deg,
                "temperature_k": r.temperature_k or 0.0,
                "pressure_pa": r.pressure_pa,
                "density_kg_m3": r.density_kg_m3 or 0.0,
                "wind_u_m_s": r.wind_u_m_s,
                "wind_v_m_s": r.wind_v_m_s,
                "wind_w_m_s": r.wind_w_m_s,
                "atmospheric_provider": r.atmospheric_provider,
                "environment_quality_flag": r.environment_quality_flag,
                "flight_phase": r.flight_phase,
            }
        )
    return out
