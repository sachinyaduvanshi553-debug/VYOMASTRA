"""Parquet Telemetry Storage Manager with index discovery."""
from pathlib import Path
from typing import List, Optional, Tuple
from ..schemas.telemetry_metadata import TelemetryMetadata
from ..schemas.telemetry_record import TelemetryRecord
from .parquet_reader import TelemetryNotFoundError, read_telemetry_metadata, read_telemetry_parquet
from .parquet_writer import write_telemetry_parquet


class TelemetryStorageManager:
    """Manages durable Parquet telemetry storage and retrieval across restarts."""

    def __init__(self, base_dir: str = "data/telemetry", max_file_mb: int = 250) -> None:
        self.base_dir = base_dir
        self.max_file_mb = max_file_mb
        Path(self.base_dir).mkdir(parents=True, exist_ok=True)

    def save(
        self,
        simulation_id: str,
        records: List[TelemetryRecord],
        metadata: TelemetryMetadata,
    ) -> Path:
        return write_telemetry_parquet(
            self.base_dir,
            simulation_id,
            records,
            metadata,
            max_file_mb=self.max_file_mb,
        )

    def load_metadata(self, simulation_id: str) -> TelemetryMetadata:
        return read_telemetry_metadata(self.base_dir, simulation_id)

    def load(
        self,
        simulation_id: str,
        offset: int = 0,
        limit: Optional[int] = None,
    ) -> Tuple[TelemetryMetadata, List[TelemetryRecord]]:
        return read_telemetry_parquet(self.base_dir, simulation_id, offset=offset, limit=limit)

    def get_parquet_path(self, simulation_id: str) -> Path:
        path = Path(self.base_dir) / f"simulation_id={simulation_id}" / "part-000.parquet"
        if not path.exists():
            raise TelemetryNotFoundError(f"No Parquet file for simulation_id={simulation_id}")
        return path

    def list_simulations(self) -> List[TelemetryMetadata]:
        out: List[TelemetryMetadata] = []
        root = Path(self.base_dir)
        if not root.exists():
            return out
        for child in sorted(root.iterdir(), reverse=True):
            if child.is_dir() and child.name.startswith("simulation_id="):
                sim_id = child.name.split("=", 1)[1]
                try:
                    out.append(self.load_metadata(sim_id))
                except Exception:
                    continue
        return out
