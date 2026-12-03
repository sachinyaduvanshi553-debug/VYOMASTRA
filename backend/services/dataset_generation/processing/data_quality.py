"""Comprehensive numerical and physical data quality assessment."""
from typing import Any, Dict
import numpy as np
import pandas as pd


def assess_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute actual quality metrics over generated dataset records (no fabricated stats)."""
    if df.empty:
        return {"valid": False, "record_count": 0, "errors": ["Dataset is empty"]}

    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(df.isna().sum().sum())
    missing_pct = round((missing_cells / max(1, total_cells)) * 100.0, 4)

    numeric_cols = df.select_dtypes(include=[np.number]).columns
    non_finite_count = int((~np.isfinite(df[numeric_cols].to_numpy(dtype=np.float64))).sum()) if len(numeric_cols) else 0

    invalid_mass = int((df["total_mass"] <= 0.0).sum())
    invalid_prop = int((df["propellant_mass"] < 0.0).sum())

    q_norms = np.sqrt(
        df["quaternion_w"] ** 2
        + df["quaternion_x"] ** 2
        + df["quaternion_y"] ** 2
        + df["quaternion_z"] ** 2
    )
    max_quat_err = float(np.max(np.abs(q_norms - 1.0)))
    invalid_quat = int((np.abs(q_norms - 1.0) > 1e-3).sum())

    # Per-scenario monotonic time and duplicate sample checks
    non_monotonic_scenarios = 0
    duplicate_samples = 0
    for _sid, grp in df.groupby("scenario_id"):
        t = grp["simulation_time"].to_numpy()
        if len(t) > 1 and np.any(np.diff(t) <= 0.0):
            non_monotonic_scenarios += 1
        duplicate_samples += int(grp.duplicated(subset=["simulation_time"]).sum())

    # Finite-difference velocity/position consistency check
    pos_vel_consistent = True
    for _sid, grp in df.groupby("scenario_id"):
        g = grp.sort_values("simulation_time")
        if len(g) >= 2:
            dt = np.diff(g["simulation_time"].to_numpy())
            dx = np.diff(g["position_x"].to_numpy())
            v_avg = 0.5 * (g["velocity_x"].to_numpy()[:-1] + g["velocity_x"].to_numpy()[1:])
            err = np.max(np.abs(dx - v_avg * dt))
            if err > 500.0:  # generous bound for 1-2s curved thrust steps
                pos_vel_consistent = False

    valid = (
        non_finite_count == 0
        and invalid_mass == 0
        and invalid_prop == 0
        and invalid_quat == 0
        and non_monotonic_scenarios == 0
        and duplicate_samples == 0
        and pos_vel_consistent
    )

    return {
        "valid": valid,
        "record_count": int(len(df)),
        "missing_value_percentage": missing_pct,
        "non_finite_count": non_finite_count,
        "invalid_mass_count": invalid_mass,
        "invalid_propellant_count": invalid_prop,
        "invalid_quaternion_count": invalid_quat,
        "max_quaternion_norm_error": round(max_quat_err, 8),
        "non_monotonic_time_scenarios": non_monotonic_scenarios,
        "duplicate_sample_count": duplicate_samples,
        "position_velocity_consistent": pos_vel_consistent,
        "coordinate_frame_verified": bool((df["coordinate_frame"] == "ECI").all()),
    }
