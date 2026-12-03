"""WebSocket Telemetry Stream Protocol Definitions."""
from datetime import datetime, timezone
from typing import Any, Dict, Literal
from pydantic import BaseModel

StreamEventType = Literal[
    "SIMULATION_STARTED",
    "TELEMETRY_UPDATE",
    "PHASE_TRANSITION",
    "SIMULATION_WARNING",
    "SIMULATION_COMPLETED",
    "SIMULATION_FAILED",
    "HISTORICAL_REPLAY",
    "ERROR",
]


class TelemetryStreamFrame(BaseModel):
    """Structured WebSocket frame for telemetry and lifecycle events."""

    simulation_id: str
    simulation_time: float
    wall_time: str
    sequence_number: int
    event_type: StreamEventType
    stream_mode: Literal["LIVE", "HISTORICAL_REPLAY"] = "LIVE"
    payload: Dict[str, Any]


def make_stream_frame(
    simulation_id: str,
    simulation_time: float,
    sequence_number: int,
    event_type: StreamEventType,
    payload: Dict[str, Any],
    stream_mode: Literal["LIVE", "HISTORICAL_REPLAY"] = "LIVE",
) -> dict:
    return TelemetryStreamFrame(
        simulation_id=simulation_id,
        simulation_time=simulation_time,
        wall_time=datetime.now(timezone.utc).isoformat(),
        sequence_number=sequence_number,
        event_type=event_type,
        stream_mode=stream_mode,
        payload=payload,
    ).model_dump()
