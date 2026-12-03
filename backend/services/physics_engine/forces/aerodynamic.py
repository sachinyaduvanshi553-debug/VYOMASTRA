"""Educational aerodynamic force and moment model in Body frame (SI units)."""
from typing import Tuple
import numpy as np
from ..core.constants import OMEGA_EARTH_RAD_S
from ..vehicle.vehicle_parameters import AeroParameters


def mach_drag_coefficient(mach: float, cfg: AeroParameters) -> float:
    """Illustrative piecewise-linear drag coefficient C_D(Mach)."""
    if mach < 0.8:
        return cfg.cd_subsonic
    if mach < 1.15:
        return cfg.cd_subsonic + ((mach - 0.8) / 0.35) * (cfg.cd_transonic_peak - cfg.cd_subsonic)
    if mach < 2.5:
        return cfg.cd_transonic_peak + ((mach - 1.15) / 1.35) * (cfg.cd_supersonic - cfg.cd_transonic_peak)
    return cfg.cd_supersonic


def compute_aerodynamic_forces_moments(
    r_eci_m: np.ndarray,
    v_eci_m_s: np.ndarray,
    r_body_to_eci: np.ndarray,
    omega_body_rad_s: np.ndarray,
    rho_kg_m3: float,
    speed_of_sound_m_s: float,
    cfg: AeroParameters,
    wind_eci_m_s: np.ndarray | None = None,
) -> Tuple[np.ndarray, np.ndarray, float, float, float]:
    """Return (F_aero_body [N], M_aero_body [N*m], q_dyn [Pa], mach, drag_n)."""
    omega_earth = np.array([0.0, 0.0, OMEGA_EARTH_RAD_S], dtype=np.float64)
    v_wind = wind_eci_m_s if wind_eci_m_s is not None else np.zeros(3, dtype=np.float64)
    v_rel_eci = v_eci_m_s - np.cross(omega_earth, r_eci_m) - v_wind
    v_rel_mag = float(np.linalg.norm(v_rel_eci))

    if v_rel_mag < 1e-6 or rho_kg_m3 <= 0.0 or cfg.reference_area_m2 <= 0.0:
        return np.zeros(3, dtype=np.float64), np.zeros(3, dtype=np.float64), 0.0, 0.0, 0.0

    v_rel_body = r_body_to_eci.T @ v_rel_eci
    q_dyn = 0.5 * rho_kg_m3 * v_rel_mag * v_rel_mag
    mach = v_rel_mag / max(1.0, speed_of_sound_m_s)

    u_body = v_rel_body / v_rel_mag
    alpha = float(np.arccos(np.clip(u_body[0], -1.0, 1.0)))
    cd = mach_drag_coefficient(mach, cfg)
    drag_mag = q_dyn * cfg.reference_area_m2 * cd

    f_drag_body = -drag_mag * u_body
    v_perp = np.array([0.0, v_rel_body[1], v_rel_body[2]], dtype=np.float64)
    v_perp_norm = float(np.linalg.norm(v_perp))
    if v_perp_norm > 1e-6:
        normal_mag = q_dyn * cfg.reference_area_m2 * cfg.cn_alpha * alpha
        f_normal_body = -normal_mag * (v_perp / v_perp_norm)
    else:
        f_normal_body = np.zeros(3, dtype=np.float64)

    f_aero_body = f_drag_body + f_normal_body
    r_cp = np.array([-cfg.static_margin_m, 0.0, 0.0], dtype=np.float64)
    m_restoring = np.cross(r_cp, f_normal_body)
    m_damping = (
        -q_dyn * cfg.reference_area_m2 * cfg.reference_length_m * cfg.damping_coeff * omega_body_rad_s
        / max(10.0, v_rel_mag)
    )
    return f_aero_body, m_restoring + m_damping, float(q_dyn), float(mach), float(drag_mag)
