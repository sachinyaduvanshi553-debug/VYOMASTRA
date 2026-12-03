"""Training-only feature normalization scaler (prevents validation/test data leakage)."""
from typing import Dict
import pandas as pd
from .feature_engineering import CAUSAL_INPUT_FEATURES


def fit_training_scaler(train_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Compute mean and std strictly from training-split records."""
    stats: Dict[str, Dict[str, float]] = {}
    for col in CAUSAL_INPUT_FEATURES:
        series = train_df[col].astype(float)
        mean_val = float(series.mean()) if len(series) else 0.0
        std_val = float(series.std(ddof=0)) if len(series) else 1.0
        if std_val < 1e-12:
            std_val = 1.0
        stats[col] = {"mean": mean_val, "std": std_val}
    return stats


def apply_scaler(df: pd.DataFrame, scaler: Dict[str, Dict[str, float]]) -> pd.DataFrame:
    """Apply fitted training scaler to any split without refitting."""
    out = df.copy()
    for col, params in scaler.items():
        if col in out.columns:
            out[col] = (out[col].astype(float) - params["mean"]) / params["std"]
    return out
