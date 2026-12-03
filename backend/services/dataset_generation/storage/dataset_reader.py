"""Parquet dataset reader for metadata, quality reports, splits, and exports."""
import json
from pathlib import Path
from typing import Any, Dict
import pandas as pd
import pyarrow.parquet as pq
from ..schemas.dataset_metadata import DatasetMetadata


class DatasetNotFoundError(FileNotFoundError):
    pass


def read_dataset_metadata(base_dir: str, dataset_id: str) -> DatasetMetadata:
    meta_path = Path(base_dir) / dataset_id / "metadata.json"
    if not meta_path.exists():
        raise DatasetNotFoundError(f"Dataset '{dataset_id}' not found.")
    return DatasetMetadata.model_validate(json.loads(meta_path.read_text(encoding="utf-8")))


def read_dataset_quality(base_dir: str, dataset_id: str) -> Dict[str, Any]:
    path = Path(base_dir) / dataset_id / "reports" / "data_quality_report.json"
    if not path.exists():
        raise DatasetNotFoundError(f"Quality report for '{dataset_id}' not found.")
    return json.loads(path.read_text(encoding="utf-8"))


def read_dataset_splits(base_dir: str, dataset_id: str) -> Dict[str, Any]:
    path = Path(base_dir) / dataset_id / "manifests" / "split_manifest.json"
    if not path.exists():
        raise DatasetNotFoundError(f"Split manifest for '{dataset_id}' not found.")
    return json.loads(path.read_text(encoding="utf-8"))


def read_split_dataframe(base_dir: str, dataset_id: str, split: str = "train") -> pd.DataFrame:
    path = Path(base_dir) / dataset_id / split / "part-000.parquet"
    if not path.exists():
        raise DatasetNotFoundError(f"Split '{split}' for '{dataset_id}' not found.")
    return pq.ParquetFile(path).read().to_pandas()
