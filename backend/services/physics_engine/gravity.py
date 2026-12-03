"""Gravitational acceleration model in ECI frame (Central + optional J2)."""
import numpy as np

MU_EARTH = 3.986004418e14  # Earth gravitational parameter [m^3/s^2]
R_EARTH_EQ = 6378137.0  # WGS84 equatorial radius [m]
J2_EARTH = 1.08262668e-3  # WGS84 J2 zonal harmonic


def gravity_eci(r_eci: np.ndarray, include_j2: bool = True) -> np.ndarray:
    """Compute gravitational acceleration vector [m/s^2] at ECI position r_eci [m]."""
    r_norm = float(np.linalg.norm(r_eci))
    if r_norm < 1.0:
        return np.zeros(3, dtype=np.float64)

    g_central = -(MU_EARTH / (r_norm**3)) * r_eci
    if not include_j2:
        return g_central

    x, y, z = float(r_eci[0]), float(r_eci[1]), float(r_eci[2])
    z2_r2 = (z / r_norm) ** 2
    factor = 1.5 * J2_EARTH * (MU_EARTH / (r_norm**2)) * ((R_EARTH_EQ / r_norm) ** 2) / r_norm

    ax_j2 = factor * x * (5.0 * z2_r2 - 1.0)
    ay_j2 = factor * y * (5.0 * z2_r2 - 1.0)
    az_j2 = factor * z * (5.0 * z2_r2 - 3.0)
    return g_central + np.array([ax_j2, ay_j2, az_j2], dtype=np.float64)
