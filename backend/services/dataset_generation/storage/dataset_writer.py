"""Parquet dataset writer creating train/validation/test splits, manifests, and quality reports."""
import json
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from ..schemas.dataset_metadata import DatasetMetadata
from ..schemas.flight_sample import FlightDatasetSample


def write_dataset_bundle(
    base_dir: str,
    metadata: DatasetMetadata,
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    scenario_manifest_df: pd.DataFrame,
    split_manifest: Dict[str, Any],
    scaler_stats: Dict[str, Any],
    quality_report: Dict[str, Any],
) -> DatasetMetadata:
    root = Path(base_dir) / metadata.dataset_id
    for sub in ("train", "validation", "test", "manifests", "reports"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    pq.write_table(pa.Table.from_pandas(train_df, preserve_index=False), root / "train" / "part-000.parquet", compression="snappy")
    pq.write_table(pa.Table.from_pandas(val_df, preserve_index=False), root / "validation" / "part-000.parquet", compression="snappy")
    pq.write_table(pa.Table.from_pandas(test_df, preserve_index=False), root / "test" / "part-000.parquet", compression="snappy")
    pq.write_table(
        pa.Table.from_pandas(scenario_manifest_df, preserve_index=False),
        root / "manifests" / "scenario_manifest.parquet",
        compression="snappy",
    )

    schema_doc = {
        "fields": {name: str(field.annotation) for name, field in FlightDatasetSample.model_fields.items()},
        "coordinate_frames": metadata.coordinate_frames,
    }
    (root / "schema.json").write_text(json.dumps(schema_doc, indent=2), encoding="utf-8")
    (root / "manifests" / "split_manifest.json").write_text(json.dumps(split_manifest, indent=2), encoding="utf-8")
    (root / "manifests" / "scaler.json").write_text(json.dumps(scaler_stats, indent=2), encoding="utf-8")
    (root / "reports" / "data_quality_report.json").write_text(json.dumps(quality_report, indent=2), encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
    updated_meta = metadata.model_copy(update={"size_bytes": total_bytes})
    (root / "metadata.json").write_text(updated_meta.model_dump_json(indent=2), encoding="utf-8")
    return updated_meta
