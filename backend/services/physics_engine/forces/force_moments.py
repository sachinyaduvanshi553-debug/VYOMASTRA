"""Aggregated forces and moments container in ECI and Body frames."""
from dataclasses import dataclass
import numpy as np


@dataclass
class ForceMomentState:
    f_gravity_eci_n: np.ndarray
    f_propulsion_eci_n: np.ndarray
    f_aerodynamic_eci_n: np.ndarray
    f_total_eci_n: np.ndarray
    m_total_body_nm: np.ndarray
    dynamic_pressure_pa: float
    mach: float
    drag_n: float
