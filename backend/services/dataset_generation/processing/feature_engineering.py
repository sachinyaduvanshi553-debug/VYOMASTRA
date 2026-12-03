"""Causal feature engineering for AI trajectory prediction (strictly no future leakage)."""
from typing import List
import pandas as pd

CAUSAL_INPUT_FEATURES: List[str] = [
    "position_x", "position_y", "position_z",
    "velocity_x", "velocity_y", "velocity_z",
    "acceleration_x", "acceleration_y", "acceleration_z",
    "quaternion_w", "quaternion_x", "quaternion_y", "quaternion_z",
    "angular_velocity_p", "angular_velocity_q", "angular_velocity_r",
    "altitude", "vertical_speed", "horizontal_speed",
    "total_mass", "propellant_fraction", "thrust", "dynamic_pressure",
    "density", "temperature", "wind_u", "wind_v", "wind_w",
]

TARGET_COLUMNS: List[str] = [
    "position_x", "position_y", "position_z",
    "velocity_x", "velocity_y", "velocity_z",
    "quaternion_w", "quaternion_x", "quaternion_y", "quaternion_z",
]


def select_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Return causal feature DataFrame ordered cleanly."""
    return df[CAUSAL_INPUT_FEATURES].copy()
