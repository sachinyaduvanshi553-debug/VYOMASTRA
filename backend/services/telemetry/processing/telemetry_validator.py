"""Telemetry sequence and physical consistency validator."""
from typing import List, Tuple
from ..schemas.telemetry_record import TelemetryRecord


def validate_telemetry_records(records: List[TelemetryRecord]) -> Tuple[bool, List[str]]:
    """Verify monotonic sequence numbers, monotonic time, and positive mass."""
    if not records:
        return False, ["Empty telemetry sequence"]

    errors: List[str] = []
    expected_seq = 0
    prev_t = -1.0
    for rec in records:
        if rec.sequence_number != expected_seq:
            errors.append(f"Sequence gap/mismatch: expected {expected_seq}, got {rec.sequence_number}")
        expected_seq += 1
        if rec.simulation_time_s < prev_t:
            errors.append(f"Non-monotonic simulation_time_s at seq {rec.sequence_number}")
        prev_t = rec.simulation_time_s
        if rec.total_mass_kg <= 0.0:
            errors.append(f"Non-positive mass at seq {rec.sequence_number}")

    return len(errors) == 0, errors
