"""Simulation event definitions and ground-impact detector."""
from dataclasses import dataclass
from typing import Callable
import numpy as np
from ..core.transformations import ecef_to_geodetic, eci_to_ecef


@dataclass
class SimulationEvent:
    time_s: float
    event_type: str
    description: str


def make_ground_impact_event() -> Callable[[float, np.ndarray], float]:
    """Create terminal event function that triggers when geodetic altitude drops below 0 m after t > 5 s."""

    def ground_impact(t: float, y: np.ndarray) -> float:
        if t < 5.0:
            return 100.0
        r_ecef = eci_to_ecef(y[0:3], t)
        _, _, alt_m = ecef_to_geodetic(r_ecef)
        return alt_m

    ground_impact.terminal = True  # type: ignore[attr-defined]
    ground_impact.direction = -1  # type: ignore[attr-defined]
    return ground_impact
