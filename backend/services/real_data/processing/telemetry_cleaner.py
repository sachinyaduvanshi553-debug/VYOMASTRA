"""Telemetry cleaning, stage segmentation, and outlier flagging (never overwrites raw files)."""
from typing import Dict, List, Tuple
from ..schemas.telemetry_schema import RealTelemetrySample


def clean_and_flag_telemetry(
    samples: List[RealTelemetrySample],
) -> Tuple[List[RealTelemetrySample], Dict[str, int]]:
    """Sort by elapsed_time_s, flag negative altitudes or duplicate timestamps without deleting."""
    sorted_samples = sorted(samples, key=lambda s: (s.flight_id, s.elapsed_time_s))
    seen_times = set()
    flags = {"duplicate_timestamps": 0, "negative_altitude": 0, "valid": 0}
    cleaned: List[RealTelemetrySample] = []

    for s in sorted_samples:
        key = (s.flight_id, s.elapsed_time_s)
        q_flag = s.observation_quality
        if key in seen_times:
            flags["duplicate_timestamps"] += 1
            q_flag = "FLAG_DUPLICATE_TIMESTAMP"
        elif s.altitude_m is not None and s.altitude_m < -100.0:
            flags["negative_altitude"] += 1
            q_flag = "FLAG_NEGATIVE_ALTITUDE"
        else:
            flags["valid"] += 1
        seen_times.add(key)
        cleaned.append(s.model_copy(update={"observation_quality": q_flag}))

    return cleaned, flags


def segment_by_stage(samples: List[RealTelemetrySample]) -> Dict[str, List[RealTelemetrySample]]:
    """Keep Stage 1 and Stage 2 observations strictly separated."""
    stages: Dict[str, List[RealTelemetrySample]] = {}
    for s in samples:
        st = s.flight_stage or "UNSPECIFIED"
        stages.setdefault(st, []).append(s)
    return stages
