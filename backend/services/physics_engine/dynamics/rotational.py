"""Rotational rigid-body equations of motion in Vehicle Body frame (SI units).

dq/dt = 0.5 * Omega(omega) @ q + k_norm * (1 - ||q||^2) * q
I * d(omega)/dt = M_body - omega x (I * omega)
"""
import numpy as np
from ..core.transformations import quat_derivative


def compute_rotational_derivatives(
    q_body_to_eci: np.ndarray,
    omega_body_rad_s: np.ndarray,
    inertia_tensor_kg_m2: np.ndarray,
    m_total_body_nm: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (dq_dt, domega_dt) for rigid-body rotation."""
    norm_err = 1.0 - float(np.dot(q_body_to_eci, q_body_to_eci))
    dq_dt = quat_derivative(q_body_to_eci, omega_body_rad_s) + 0.5 * norm_err * q_body_to_eci

    i_omega = inertia_tensor_kg_m2 @ omega_body_rad_s
    rhs_moment = m_total_body_nm - np.cross(omega_body_rad_s, i_omega)
    domega_dt = np.linalg.solve(inertia_tensor_kg_m2, rhs_moment)
    return dq_dt, domega_dt
