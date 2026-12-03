"""Configurable multi-horizon sequence window generator."""
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from .feature_engineering import CAUSAL_INPUT_FEATURES, TARGET_COLUMNS


def generate_multi_horizon_windows(
    scenario_df: pd.DataFrame,
    input_history_s: float,
    prediction_horizons_s: List[float],
    tolerance_s: float = 0.25,
) -> Tuple[np.ndarray, Dict[float, np.ndarray], int]:
    """Build (X_windows, {horizon_s: Y_targets}, valid_window_count) for a single scenario.

    Explicitly validates that both the full historical window and each target horizon exist
    in the scenario timestamps without crossing scenario boundaries.
    """
    df = scenario_df.sort_values("simulation_time").reset_index(drop=True)
    times = df["simulation_time"].to_numpy(dtype=np.float64)
    if len(times) < 3:
        return np.empty((0, 0, len(CAUSAL_INPUT_FEATURES))), {}, 0

    dt = float(np.median(np.diff(times)))
    hist_steps = max(2, int(round(input_history_s / max(1e-3, dt))))
    x_mat = df[CAUSAL_INPUT_FEATURES].to_numpy(dtype=np.float64)
    y_mat = df[TARGET_COLUMNS].to_numpy(dtype=np.float64)

    max_h = max(prediction_horizons_s) if prediction_horizons_s else 0.0
    x_list: List[np.ndarray] = []
    y_dict: Dict[float, List[np.ndarray]] = {h: [] for h in prediction_horizons_s}

    for end_idx in range(hist_steps - 1, len(times)):
        t_cur = times[end_idx]
        if t_cur - times[0] < input_history_s - tolerance_s:
            continue
        if t_cur + max_h > times[-1] + tolerance_s:
            break

        # Locate target index for every requested horizon
        targets_ok = True
        horizon_rows: Dict[float, np.ndarray] = {}
        for h in prediction_horizons_s:
            target_t = t_cur + h
            idx_h = int(np.argmin(np.abs(times - target_t)))
            if abs(times[idx_h] - target_t) > max(dt, tolerance_s):
                targets_ok = False
                break
            horizon_rows[h] = y_mat[idx_h]

        if not targets_ok:
            continue

        x_list.append(x_mat[end_idx - hist_steps + 1 : end_idx + 1])
        for h in prediction_horizons_s:
            y_dict[h].append(horizon_rows[h])

    if not x_list:
        return np.empty((0, hist_steps, len(CAUSAL_INPUT_FEATURES))), {h: np.empty((0, len(TARGET_COLUMNS))) for h in prediction_horizons_s}, 0

    return (
        np.stack(x_list, axis=0),
        {h: np.stack(vals, axis=0) for h, vals in y_dict.items()},
        len(x_list),
    )
