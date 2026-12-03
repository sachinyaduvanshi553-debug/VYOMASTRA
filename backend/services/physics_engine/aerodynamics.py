"""Aerodynamic forces and restoring/damping moments in Vehicle Body frame (SI units)."""
from dataclasses import dataclass
from typing import Tuple
import numpy as np

from .frames import OMEGA_EARTH


@dataclass
class AeroConfig:
    """Simplified educational aerodynamic parameter set."""

    reference_area_m2: float
    reference_length_m: float
    cd_subsonic: float = 0.28
    cd_transonic_peak: float = 0.58
    cd_supersonic: float = 0.34
    cn_alpha: float = 2.8  # Normal force slope [1/rad]
    static_margin_m: float = 0.8  # (x_cp - x_cg) > 0 => weathercock stable [m]
    damping_coeff: float = 0.35  # Rotational aerodynamic damping factor


def mach_drag_coefficient(mach: float, cfg: AeroConfig) -> float:
    """Smooth piecewise-linear drag coefficient C_D(Mach) for slender launch vehicles."""
    if mach < 0.8:
        return cfg.cd_subsonic
    if mach < 1.15:
        t = (mach - 0.8) / 0.35
        return cfg.cd_subsonic + t * (cfg.cd_transonic_peak - cfg.cd_subsonic)
    if mach < 2.5:
        t = (mach - 1.15) / 1.35
        return cfg.cd_transonic_peak + t * (cfg.cd_supersonic - cfg.cd_transonic_peak)
    return cfg.cd_supersonic


def compute_aerodynamics_body(
    r_eci: np.ndarray,
    v_eci: np.ndarray,
    r_body_to_eci: np.ndarray,
    omega_body: np.ndarray,
    rho_kg_m3: float,
    speed_of_sound_m_s: float,
    cfg: AeroConfig,
) -> Tuple[np.ndarray, np.ndarray, float, float, float]:
    """Compute (F_aero_body [N], M_aero_body [N*m], dynamic_pressure [Pa], mach, drag_n)."""
    # Atmosphere co-rotates with Earth: v_air_eci = omega_earth x r_eci
    omega_earth_vec = np.array([0.0, 0.0, OMEGA_EARTH], dtype=np.float64)
    v_rel_eci = v_eci - np.cross(omega_earth_vec, r_eci)
    v_rel_mag = float(np.linalg.norm(v_rel_eci))

    if v_rel_mag < 1e-4 or rho_kg_m3 < 1e-12:
        return np.zeros(3, dtype=np.float64), np.zeros(3, dtype=np.float64), 0.0, 0.0, 0.0

    v_rel_body = r_body_to_eci.T @ v_rel_eci
    q_dyn = 0.5 * rho_kg_m3 * v_rel_mag * v_rel_mag
    mach = v_rel_mag / max(1.0, speed_of_sound_m_s)

    # Unit velocity vector in body frame
    u_body = v_rel_body / v_rel_mag
    # Angle of attack magnitude between +X_b and v_rel_body
    cos_alpha = float(np.clip(u_body[0], -1.0, 1.0))
    alpha = float(np.arccos(cos_alpha))

    cd = mach_drag_coefficient(mach, cfg)
    drag_mag = q_dyn * cfg.reference_area_m2 * cd

    # Axial drag opposes velocity; normal force acts perpendicular to +X_b
    f_drag_body = -drag_mag * u_body
    v_perp = np.array([0.0, v_rel_body[1], v_rel_body[2]], dtype=np.float64)
    v_perp_norm = float(np.linalg.norm(v_perp))
    if v_perp_norm > 1e-6:
        normal_mag = q_dyn * cfg.reference_area_m2 * cfg.cn_alpha * alpha
        f_normal_body = -normal_mag * (v_perp / v_perp_norm)
    else:
        f_normal_body = np.zeros(3, dtype=np.float64)

    f_aero_body = f_drag_body + f_normal_body

    # Restoring moment: r_cp_from_cg x F_normal (CP aft of CG => -static_margin along X_b)
    r_cp = np.array([-cfg.static_margin_m, 0.0, 0.0], dtype=np.float64)
    m_restoring = np.cross(r_cp, f_normal_body)

    # Aerodynamic rotational damping moment
    m_damping = -q_dyn * cfg.reference_area_m2 * cfg.reference_length_m * cfg.damping_coeff * omega_body / max(
        10.0, v_rel_mag
    )
    m_aero_body = m_restoring + m_damping

    return f_aero_body, m_aero_body, float(q_dyn), float(mach), float(drag_mag)
