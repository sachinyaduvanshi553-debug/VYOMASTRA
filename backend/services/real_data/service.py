"""Real-World Data Service managing sources, raw manifests, and Kaggle export."""
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .ingestion import list_raw_manifests, register_raw_file
from .schemas import ProvenanceRecord, RealFlightMetadata, RealTelemetrySample
from .sources import (
    NASASoundingRocketSource,
    RocketFlightDatabaseSource,
    SpaceTrackOrbitalSource,
    SpaceXTelemetrySource,
)
from .validation import generate_real_data_quality_report, is_eligible_for_real_training


class RealDataService:
    """Facade for real-world rocket data acquisition, provenance, and Kaggle export."""

    def __init__(self, base_dir: Optional[str] = None) -> None:
        default_dir = Path(__file__).resolve().parents[3] / "data" / "real"
        self.base_dir = Path(base_dir) if base_dir is not None else default_dir
        self.raw_dir = self.base_dir / "raw"
        self.processed_dir = self.base_dir / "processed"
        self.manifest_dir = self.base_dir / "manifests"
        self.kaggle_dir = self.base_dir / "kaggle_export"
        for d in (self.raw_dir, self.processed_dir, self.manifest_dir, self.kaggle_dir):
            d.mkdir(parents=True, exist_ok=True)

        self.spacex = SpaceXTelemetrySource()
        self.rfdb = RocketFlightDatabaseSource()
        self.nasa = NASASoundingRocketSource()
        self.spacetrack = SpaceTrackOrbitalSource()

    def list_sources(self) -> List[Dict[str, Any]]:
        return [
            self.rfdb.get_catalog_entry(),
            self.spacex.get_catalog_entry(),
            self.nasa.get_catalog_entry(),
            self.spacetrack.get_catalog_entry(),
        ]

    def register_existing_zenodo_archive(self) -> Optional[ProvenanceRecord]:
        zip_path = self.raw_dir / "rocket_flight_database" / "rocket-flight-database-v1.2.0.zip"
        if not zip_path.exists():
            return None
        return register_raw_file(
            zip_path,
            source_name=self.rfdb.source_name,
            source_url=self.rfdb.source_url,
            license_name=self.rfdb.license,
            provenance_class="REAL_MEASURED",
            manifest_dir=self.manifest_dir,
        )

    def list_manifests(self) -> List[ProvenanceRecord]:
        self.register_existing_zenodo_archive()
        return list_raw_manifests(self.manifest_dir)

    def get_zenodo_flights(self) -> List[RealFlightMetadata]:
        zip_path = self.raw_dir / "rocket_flight_database" / "rocket-flight-database-v1.2.0.zip"
        if not zip_path.exists():
            return []
        return self.rfdb.parse_zip_archive(zip_path)

    def export_kaggle_dataset(self, samples: List[RealTelemetrySample], dataset_name: str = "vyomastra_real_v1") -> Path:
        """Export eligible real-world telemetry to Kaggle-compatible Parquet + manifest."""
        eligible = [s for s in samples if is_eligible_for_real_training(s.provenance_class)]
        if not eligible:
            raise ValueError("No eligible real-world samples to export (synthetic/unknown rejected).")

        out_dir = self.kaggle_dir / dataset_name
        out_dir.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame([s.model_dump() for s in eligible])
        pq.write_table(pa.Table.from_pandas(df, preserve_index=False), out_dir / "real_telemetry.parquet", compression="snappy")
        report = generate_real_data_quality_report(eligible)
        (out_dir / "quality_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        return out_dir


_REAL_DATA_SERVICE: Optional[RealDataService] = None


def get_real_data_service() -> RealDataService:
    global _REAL_DATA_SERVICE
    if _REAL_DATA_SERVICE is None:
        _REAL_DATA_SERVICE = RealDataService()
    return _REAL_DATA_SERVICE
