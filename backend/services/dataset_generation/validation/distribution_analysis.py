"""Dataset distribution statistics computed strictly from generated records."""
from typing import Any, Dict
import pandas as pd


def compute_distribution_summary(df: pd.DataFrame) -> Dict[str, Any]:
    if df.empty:
        return {}

    def _stats(series: pd.Series) -> Dict[str, float]:
        return {
            "min": round(float(series.min()), 3),
            "mean": round(float(series.mean()), 3),
            "max": round(float(series.max()), 3),
            "std": round(float(series.std(ddof=0)), 3),
        }

    durations = df.groupby("scenario_id")["simulation_time"].max()
    return {
        "scenario_count": int(df["scenario_id"].nunique()),
        "simulation_count": int(df["simulation_id"].nunique()),
        "sample_count": int(len(df)),
        "duration_s": _stats(durations),
        "altitude_m": _stats(df["altitude"]),
        "air_relative_velocity_m_s": _stats(df["air_relative_velocity"]),
        "total_mass_kg": _stats(df["total_mass"]),
        "density_kg_m3": _stats(df["density"]),
        "temperature_k": _stats(df["temperature"]),
        "scenario_category_counts": {str(k): int(v) for k, v in df["scenario_category"].value_counts().items()},
    }
