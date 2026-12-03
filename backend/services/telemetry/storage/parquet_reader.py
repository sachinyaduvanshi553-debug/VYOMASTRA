"""PyArrow Parquet reader for durable simulation telemetry retrieval."""
import json
from pathlib import Path
from typing import List, Optional, Tuple
import pandas as pd
import pyarrow.parquet as pq
from ..schemas.telemetry_metadata import TelemetryMetadata
from ..schemas.telemetry_record import TelemetryRecord


class TelemetryNotFoundError(FileNotFoundError):
    """Raised when telemetry directory/files for a simulation_id do not exist."""


class TelemetryCorruptError(RuntimeError):
    """Raised when Parquet or metadata manifest is unreadable or corrupt."""


def read_telemetry_metadata(base_dir: str, simulation_id: str) -> TelemetryMetadata:
    sim_dir = Path(base_dir) / f"simulation_id={simulation_id}"
    meta_path = sim_dir / "metadata.json"
    if not meta_path.exists():
        raise TelemetryNotFoundError(f"No metadata manifest for simulation_id={simulation_id}")
    try:
        return TelemetryMetadata.model_validate(json.loads(meta_path.read_text(encoding="utf-8")))
    except Exception as exc:
        raise TelemetryCorruptError(f"Corrupt metadata manifest for {simulation_id}: {exc}") from exc


def read_telemetry_parquet(
    base_dir: str,
    simulation_id: str,
    offset: int = 0,
    limit: Optional[int] = None,
) -> Tuple[TelemetryMetadata, List[TelemetryRecord]]:
    sim_dir = Path(base_dir) / f"simulation_id={simulation_id}"
    parquet_path = sim_dir / "part-000.parquet"
    if not parquet_path.exists():
        raise TelemetryNotFoundError(f"No Parquet telemetry for simulation_id={simulation_id}")

    metadata = read_telemetry_metadata(base_dir, simulation_id)
    try:
        # Read single Parquet file directly (avoids Hive partition collision on simulation_id=<id>/ directory)
        table = pq.ParquetFile(parquet_path).read()
        df = table.to_pandas()
    except Exception as exc:
        raise TelemetryCorruptError(f"Corrupt Parquet file for {simulation_id}: {exc}") from exc

    if offset > 0:
        df = df.iloc[offset:]
    if limit is not None and limit > 0:
        df = df.iloc[:limit]

    if "wall_timestamp" in df.columns:
        df = df.drop(columns=["wall_timestamp"])

    df = df.astype(object).where(pd.notnull(df), None)
    records = [TelemetryRecord.model_validate(row) for row in df.to_dict(orient="records")]
    return metadata, records
