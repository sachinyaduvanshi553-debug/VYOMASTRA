"""Coupled 6-DOF rigid-body dynamics evaluator."""
import numpy as np
from .rotational import compute_rotational_derivatives
from .translational import compute_translational_derivatives


def assemble_six_dof_derivatives(
    v_eci_m_s: np.ndarray,
    f_total_eci_n: np.ndarray,
    total_mass_kg: float,
    q_body_to_eci: np.ndarray,
    omega_body_rad_s: np.ndarray,
    inertia_tensor_kg_m2: np.ndarray,
    m_total_body_nm: np.ndarray,
) -> np.ndarray:
    """Return 13-element state derivative [dr_dt, dv_dt, dq_dt, domega_dt]."""
    dr_dt, dv_dt = compute_translational_derivatives(v_eci_m_s, f_total_eci_n, total_mass_kg)
    dq_dt, domega_dt = compute_rotational_derivatives(
        q_body_to_eci, omega_body_rad_s, inertia_tensor_kg_m2, m_total_body_nm
    )
    return np.concatenate((dr_dt, dv_dt, dq_dt, domega_dt))
