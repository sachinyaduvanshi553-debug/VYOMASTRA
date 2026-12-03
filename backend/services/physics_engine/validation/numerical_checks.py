"""Post-simulation numerical consistency and physical validity checks."""
from typing import Any, Dict, List
import numpy as np
from ..simulation.simulation_result import SimulationResult


def validate_simulation_result(result: SimulationResult) -> Dict[str, Any]:
    """Validate finiteness, quaternion unit-norm, positive mass, and monotonic time."""
    if not result.samples:
        return {"valid": False, "checks": {"non_empty": False}, "errors": ["No trajectory samples"]}

    max_quat_err = 0.0
    min_mass = float("inf")
    non_finite_count = 0
    prev_t = -1.0
    monotonic_time = True

    for s in result.samples:
        t = float(s["t_s"])
        if t <= prev_t:
            monotonic_time = False
        prev_t = t

        mass = float(s["mass_kg"])
        min_mass = min(min_mass, mass)

        q = np.array(s["q_body_to_eci"], dtype=np.float64)
        max_quat_err = max(max_quat_err, abs(float(np.linalg.norm(q)) - 1.0))

        numeric_fields = [s["altitude_m"], s["speed_m_s"], s["thrust_n"], s["drag_n"], mass]
        if not np.all(np.isfinite(numeric_fields)):
            non_finite_count += 1

    checks = {
        "all_finite": non_finite_count == 0,
        "monotonic_time": monotonic_time,
        "positive_mass": min_mass > 0.0,
        "quaternion_unit_norm": max_quat_err < 1e-4,
    }
    errors: List[str] = [k for k, ok in checks.items() if not ok]

    return {
        "valid": all(checks.values()),
        "checks": checks,
        "metrics": {
            "max_quaternion_norm_error": max_quat_err,
            "min_mass_kg": min_mass,
            "sample_count": len(result.samples),
        },
        "errors": errors,
    }
