"""Analytical validation helper functions."""
import numpy as np
from ..dynamics.rotational import compute_rotational_derivatives
from ..dynamics.translational import compute_translational_derivatives
from ..integration.numerical_integrator import IntegratorSettings, integrate_ode


def verify_constant_velocity_motion(v0: np.ndarray, duration_s: float = 10.0) -> float:
    """Integrate zero-force translational motion and return max position error [m]."""
    r0 = np.zeros(3, dtype=np.float64)
    y0 = np.concatenate((r0, v0))
    t_eval = np.linspace(0.0, duration_s, 11)

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        dr, dv = compute_translational_derivatives(y[3:6], np.zeros(3), 100.0)
        return np.concatenate((dr, dv))

    sol = integrate_ode(rhs, (0.0, duration_s), y0, t_eval, IntegratorSettings(method="RK45"))
    r_expected = np.outer(v0, t_eval)
    return float(np.max(np.abs(sol.y[0:3, :] - r_expected)))


def verify_principal_axis_rotation(omega_z: float = 0.5, duration_s: float = 4.0) -> float:
    """Integrate torque-free principal-axis rotation and return final quaternion norm error."""
    q0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)
    omega0 = np.array([0.0, 0.0, omega_z], dtype=np.float64)
    inertia = np.diag([10.0, 20.0, 20.0])
    y0 = np.concatenate((q0, omega0))
    t_eval = np.linspace(0.0, duration_s, 21)

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        dq, domega = compute_rotational_derivatives(y[0:4], y[4:7], inertia, np.zeros(3))
        return np.concatenate((dq, domega))

    sol = integrate_ode(rhs, (0.0, duration_s), y0, t_eval, IntegratorSettings(method="DOP853"))
    q_final = sol.y[0:4, -1]
    return float(abs(np.linalg.norm(q_final) - 1.0))
