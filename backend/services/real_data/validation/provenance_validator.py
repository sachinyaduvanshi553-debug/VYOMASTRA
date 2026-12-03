"""Provenance enforcement and real-data quality reporting."""
from typing import Any, Dict, List
import pandas as pd
from ..schemas.provenance_schema import ELIGIBLE_REAL_TRAINING_CLASSES, ProvenanceClass
from ..schemas.telemetry_schema import RealTelemetrySample


def is_eligible_for_real_training(provenance_class: ProvenanceClass) -> bool:
    """Reject SYNTHETIC_SIMULATED, SIMULATOR_RECONSTRUCTED, and UNKNOWN_PROVENANCE from real training."""
    return provenance_class in ELIGIBLE_REAL_TRAINING_CLASSES


def generate_real_data_quality_report(samples: List[RealTelemetrySample]) -> Dict[str, Any]:
    if not samples:
        return {"sample_count": 0, "flight_count": 0, "eligible_for_training": False}

    df = pd.DataFrame([s.model_dump() for s in samples])
    prov_counts = {str(k): int(v) for k, v in df["provenance_class"].value_counts().items()}
    veh_counts = {str(k): int(v) for k, v in df["vehicle_name"].value_counts().items()}
    src_counts = {str(k): int(v) for k, v in df["source_name"].value_counts().items()}
    durations = df.groupby("flight_id")["elapsed_time_s"].max()

    return {
        "sample_count": int(len(df)),
        "flight_count": int(df["flight_id"].nunique()),
        "provenance_distribution": prov_counts,
        "vehicle_distribution": veh_counts,
        "source_distribution": src_counts,
        "missing_altitude_count": int(df["altitude_m"].isna().sum()),
        "missing_velocity_count": int(df["velocity_m_s"].isna().sum()),
        "flight_duration_max_s": round(float(durations.max()), 2),
        "eligible_for_training": all(is_eligible_for_real_training(p) for p in df["provenance_class"].unique()),
    }
