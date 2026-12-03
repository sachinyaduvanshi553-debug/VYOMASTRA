"""PyArrow Parquet writer for durable simulation telemetry storage."""
import json
from pathlib import Path
from typing import List
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from ..schemas.telemetry_metadata import TelemetryMetadata
from ..schemas.telemetry_record import TelemetryRecord


def write_telemetry_parquet(
    base_dir: str,
    simulation_id: str,
    records: List[TelemetryRecord],
    metadata: TelemetryMetadata,
    compression: str = "snappy",
    max_file_mb: int = 250,
) -> Path:
    """Persist TelemetryRecords to data/telemetry/simulation_id=<id>/part-000.parquet + metadata.json."""
    if not records:
        raise ValueError("Cannot write empty telemetry record list to Parquet.")

    sim_dir = Path(base_dir) / f"simulation_id={simulation_id}"
    sim_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = sim_dir / "part-000.parquet"
    meta_path = sim_dir / "metadata.json"

    df = pd.DataFrame([r.model_dump() for r in records])
    df["wall_timestamp"] = pd.to_datetime(df["wall_time_utc"], utc=True)
    table = pa.Table.from_pandas(df, preserve_index=False)

    pq.write_table(
        table,
        parquet_path,
        compression=compression,
        coerce_timestamps="us",
    )

    size_mb = parquet_path.stat().st_size / (1024.0 * 1024.0)
    if size_mb > max_file_mb:
        parquet_path.unlink(missing_ok=True)
        raise ValueError(f"Parquet file ({size_mb:.2f} MB) exceeded MAX_TELEMETRY_FILE_MB={max_file_mb}")

    updated_meta = metadata.model_copy(
        update={
            "record_count": len(records),
            "parquet_path": str(parquet_path),
            "compression": compression,
        }
    )
    meta_path.write_text(updated_meta.model_dump_json(indent=2), encoding="utf-8")
    return parquet_path
