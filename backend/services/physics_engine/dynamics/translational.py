"""Translational rigid-body equations of motion in ECI frame (SI units).

dr/dt = v
dv/dt = F_total_eci / m
"""
import numpy as np


def compute_translational_derivatives(
    v_eci_m_s: np.ndarray,
    f_total_eci_n: np.ndarray,
    total_mass_kg: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (dr_dt, dv_dt) in ECI frame."""
    if total_mass_kg <= 0.0:
        raise ValueError(f"total_mass_kg must be positive, got {total_mass_kg}")
    return v_eci_m_s.astype(np.float64), (f_total_eci_n / total_mass_kg).astype(np.float64)
