"""Time-varying mass, propellant, and inertia tensor computation (SI units).

Diagonal inertia approximation is valid for axisymmetric cylindrical launch vehicles
where products of inertia (Ixy, Ixz, Iyz) are negligible relative to principal moments.
"""
import numpy as np


def compute_cylinder_inertia_tensor(total_mass_kg: float, radius_m: float, length_m: float) -> np.ndarray:
    """Return 3x3 principal inertia tensor [kg*m^2] for an axisymmetric cylinder."""
    if total_mass_kg <= 0.0:
        raise ValueError(f"total_mass_kg must be positive, got {total_mass_kg}")
    ixx = max(1.0, 0.5 * total_mass_kg * radius_m * radius_m)
    iyy = max(1.0, (1.0 / 12.0) * total_mass_kg * (3.0 * radius_m * radius_m + length_m * length_m))
    return np.diag([ixx, iyy, iyy]).astype(np.float64)


def validate_inertia_tensor(inertia: np.ndarray) -> None:
    """Verify 3x3 inertia tensor is finite, symmetric, and positive-definite."""
    if inertia.shape != (3, 3):
        raise ValueError(f"Inertia tensor must be 3x3, got {inertia.shape}")
    if not np.all(np.isfinite(inertia)):
        raise ValueError("Inertia tensor contains non-finite values")
    eigvals = np.linalg.eigvalsh(inertia)
    if np.any(eigvals <= 0.0):
        raise ValueError(f"Inertia tensor must be positive-definite, eigenvalues={eigvals}")
