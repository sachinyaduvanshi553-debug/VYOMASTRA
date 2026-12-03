"""6-DOF Rigid-Body State Representation (SI units).

Quaternion Convention:
- Ordering: [qw, qx, qy, qz] (scalar-first)
- Normalization: Unit norm ||q||_2 = 1
- Rotation direction: Body-to-ECI (R_IB), such that v_eci = R_IB @ v_body
- Coordinate handedness: Right-handed throughout (ECI, ECEF, ENU, Body)
- Body frame: +X_b nose (thrust axis), +Y_b right, +Z_b down-right-hand
- Angular velocity omega: Body frame [p, q, r] in rad/s
- Position r & velocity v: ECI frame in m and m/s
"""
from dataclasses import dataclass, field
import numpy as np


@dataclass
class RigidBodyState:
    """Complete 6-DOF rigid-body state at simulation time t_s."""

    t_s: float
    r_eci_m: np.ndarray  # shape (3,)
    v_eci_m_s: np.ndarray  # shape (3,)
    q_body_to_eci: np.ndarray  # shape (4,) [qw, qx, qy, qz]
    omega_body_rad_s: np.ndarray  # shape (3,) [p, q, r]
    total_mass_kg: float
    propellant_remaining_kg: float
    flight_phase: str = "PRE_LAUNCH"
    metadata: dict = field(default_factory=dict)

    def to_vector(self) -> np.ndarray:
        """Pack 13-element ODE state vector [r(3), v(3), q(4), omega(3)]."""
        return np.concatenate((self.r_eci_m, self.v_eci_m_s, self.q_body_to_eci, self.omega_body_rad_s))

    @classmethod
    def from_vector(
        cls,
        t_s: float,
        y: np.ndarray,
        total_mass_kg: float,
        propellant_remaining_kg: float,
        flight_phase: str = "FLIGHT",
    ) -> "RigidBodyState":
        """Unpack 13-element ODE state vector into RigidBodyState."""
        q = y[6:10].astype(np.float64)
        norm = float(np.linalg.norm(q))
        if norm > 1e-12:
            q = q / norm
        return cls(
            t_s=float(t_s),
            r_eci_m=y[0:3].astype(np.float64),
            v_eci_m_s=y[3:6].astype(np.float64),
            q_body_to_eci=q,
            omega_body_rad_s=y[10:13].astype(np.float64),
            total_mass_kg=float(total_mass_kg),
            propellant_remaining_kg=float(propellant_remaining_kg),
            flight_phase=flight_phase,
        )
