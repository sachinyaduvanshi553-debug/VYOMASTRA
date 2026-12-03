"""Configurable gravity force model in ECI frame (SI units)."""
import numpy as np
from ..core.constants import J2_EARTH, MU_EARTH_M3_S2, WGS84_A_M


def compute_gravity_acceleration_eci(r_eci_m: np.ndarray, model: str = "CENTRAL_J2") -> np.ndarray:
    """Compute gravitational acceleration [m/s^2] in ECI frame."""
    r_norm = float(np.linalg.norm(r_eci_m))
    if r_norm < 1.0:
        return np.zeros(3, dtype=np.float64)

    if model == "NONE":
        return np.zeros(3, dtype=np.float64)
    if model == "UNIFORM_Z":
        return np.array([0.0, 0.0, -9.80665], dtype=np.float64)

    g_central = -(MU_EARTH_M3_S2 / (r_norm**3)) * r_eci_m
    if model == "CENTRAL":
        return g_central

    # CENTRAL_J2
    x, y, z = float(r_eci_m[0]), float(r_eci_m[1]), float(r_eci_m[2])
    z2_r2 = (z / r_norm) ** 2
    factor = 1.5 * J2_EARTH * (MU_EARTH_M3_S2 / (r_norm**2)) * ((WGS84_A_M / r_norm) ** 2) / r_norm
    return g_central + np.array(
        [factor * x * (5.0 * z2_r2 - 1.0), factor * y * (5.0 * z2_r2 - 1.0), factor * z * (5.0 * z2_r2 - 3.0)],
        dtype=np.float64,
    )
