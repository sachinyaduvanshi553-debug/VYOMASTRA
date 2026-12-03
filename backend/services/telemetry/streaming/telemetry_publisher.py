"""Simulation telemetry publisher connecting physics outputs to WebSocket subscribers."""
from typing import List
from ..schemas.telemetry_metadata import TelemetryMetadata
from ..schemas.telemetry_record import TelemetryRecord
from .stream_protocol import make_stream_frame
from .websocket_manager import TelemetryWebSocketManager


class TelemetryPublisher:
    """Publishes actual physics-engine telemetry frames and lifecycle events."""

    def __init__(self, ws_manager: TelemetryWebSocketManager) -> None:
        self.ws_manager = ws_manager

    def publish_simulation_run(
        self,
        metadata: TelemetryMetadata,
        records: List[TelemetryRecord],
    ) -> None:
        sim_id = metadata.simulation_id
        self.ws_manager.publish_nowait(
            sim_id,
            make_stream_frame(
                sim_id,
                0.0,
                0,
                "SIMULATION_STARTED",
                {"vehicle_name": metadata.vehicle_name, "integrator": metadata.integrator},
                stream_mode="LIVE",
            ),
        )

        for w in metadata.warnings:
            self.ws_manager.publish_nowait(
                sim_id,
                make_stream_frame(sim_id, 0.0, 0, "SIMULATION_WARNING", {"message": w}, stream_mode="LIVE"),
            )

        prev_phase = ""
        for rec in records:
            if prev_phase and rec.flight_phase != prev_phase:
                self.ws_manager.publish_nowait(
                    sim_id,
                    make_stream_frame(
                        sim_id,
                        rec.simulation_time_s,
                        rec.sequence_number,
                        "PHASE_TRANSITION",
                        {"from": prev_phase, "to": rec.flight_phase},
                        stream_mode="LIVE",
                    ),
                )
            prev_phase = rec.flight_phase
            self.ws_manager.publish_nowait(
                sim_id,
                make_stream_frame(
                    sim_id,
                    rec.simulation_time_s,
                    rec.sequence_number,
                    "TELEMETRY_UPDATE",
                    rec.model_dump(),
                    stream_mode="LIVE",
                ),
            )

        self.ws_manager.publish_nowait(
            sim_id,
            make_stream_frame(
                sim_id,
                records[-1].simulation_time_s if records else 0.0,
                len(records),
                "SIMULATION_COMPLETED",
                {"summary": metadata.summary},
                stream_mode="LIVE",
            ),
        )

    def publish_failure(self, simulation_id: str, error_message: str) -> None:
        self.ws_manager.publish_nowait(
            simulation_id,
            make_stream_frame(
                simulation_id,
                0.0,
                0,
                "SIMULATION_FAILED",
                {"error": error_message},
                stream_mode="LIVE",
            ),
        )
