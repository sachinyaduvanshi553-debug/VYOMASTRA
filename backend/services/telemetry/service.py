"""Unified Telemetry Service coordinating validation, Parquet persistence, and WebSocket streaming."""
from typing import List, Optional, Tuple
from app.config import get_settings
from services.physics_engine.simulation.simulation_result import SimulationResult
from .processing import build_telemetry_metadata, build_telemetry_records, validate_telemetry_records
from .schemas import TelemetryMetadata, TelemetryRecord
from .storage import TelemetryStorageManager
from .streaming import TelemetryPublisher, TelemetryWebSocketManager


class TelemetryService:
    """Facade for telemetry building, Parquet persistence, and bounded WebSocket streaming."""

    def __init__(self) -> None:
        settings = get_settings()
        self.storage = TelemetryStorageManager(
            base_dir=settings.telemetry_storage_dir,
            max_file_mb=settings.max_telemetry_file_mb,
        )
        self.ws_manager = TelemetryWebSocketManager(queue_capacity=settings.ws_queue_capacity)
        self.publisher = TelemetryPublisher(self.ws_manager)

    def persist_and_publish(
        self,
        result: SimulationResult,
        environment_model: str,
        mission_id: Optional[str] = None,
        vehicle_id: Optional[str] = None,
    ) -> Tuple[TelemetryMetadata, List[TelemetryRecord]]:
        records = build_telemetry_records(result, mission_id=mission_id, vehicle_id=vehicle_id)
        ok, errs = validate_telemetry_records(records)
        if not ok:
            raise ValueError(f"Telemetry validation failed: {errs}")

        metadata = build_telemetry_metadata(
            result,
            environment_model=environment_model,
            mission_id=mission_id,
            vehicle_id=vehicle_id,
        )
        parquet_path = self.storage.save(result.simulation_id, records, metadata)
        metadata.parquet_path = str(parquet_path)
        self.publisher.publish_simulation_run(metadata, records)
        return metadata, records


_TELEMETRY_SERVICE: Optional[TelemetryService] = None


def get_telemetry_service() -> TelemetryService:
    global _TELEMETRY_SERVICE
    if _TELEMETRY_SERVICE is None:
        _TELEMETRY_SERVICE = TelemetryService()
    return _TELEMETRY_SERVICE
