"""Phase 8 real-data provenance, Zenodo archive, Kaggle export, and AI inference tests."""
import json
import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from app.main import app  # noqa: E402
from services.ai_prediction.model_loader import ModelNotTrainedError, SchemaCompatibilityError, load_and_verify_model_bundle  # noqa: E402
from services.real_data.processing import clean_and_flag_telemetry, segment_by_stage  # noqa: E402
from services.real_data.schemas import RealTelemetrySample  # noqa: E402
from services.real_data.service import RealDataService  # noqa: E402
from services.real_data.validation import is_eligible_for_real_training  # noqa: E402


def test_provenance_classification_policy():
    assert is_eligible_for_real_training("REAL_MEASURED") is True
    assert is_eligible_for_real_training("VIDEO_EXTRACTED") is True
    assert is_eligible_for_real_training("SYNTHETIC_SIMULATED") is False
    assert is_eligible_for_real_training("SIMULATOR_RECONSTRUCTED") is False
    assert is_eligible_for_real_training("UNKNOWN_PROVENANCE") is False


def test_zenodo_archive_manifest_and_parsing():
    svc = RealDataService()
    manifests = svc.list_manifests()
    assert len(manifests) >= 1
    assert any(m.provenance_class == "REAL_MEASURED" and len(m.sha256_checksum) == 64 for m in manifests)

    flights = svc.get_zenodo_flights()
    assert len(flights) >= 1


def test_cleaning_stage_segmentation_and_kaggle_export(tmp_path):
    svc = RealDataService(base_dir=str(tmp_path))
    s1 = RealTelemetrySample(
        flight_id="f-001",
        vehicle_name="Falcon 9",
        launch_provider="SpaceX",
        elapsed_time_s=10.0,
        altitude_m=1200.0,
        velocity_m_s=150.0,
        flight_stage="STAGE_1",
        source_name="SpaceX Webcast",
        provenance_class="VIDEO_EXTRACTED",
        measurement_method="OCR",
    )
    s2 = s1.model_copy(update={"elapsed_time_s": 120.0, "flight_stage": "STAGE_2"})
    cleaned, flags = clean_and_flag_telemetry([s2, s1])
    assert cleaned[0].elapsed_time_s == 10.0
    assert flags["valid"] == 2
    segs = segment_by_stage(cleaned)
    assert "STAGE_1" in segs and "STAGE_2" in segs

    out_dir = svc.export_kaggle_dataset(cleaned, "test_real_v1")
    assert (out_dir / "real_telemetry.parquet").exists()
    assert (out_dir / "quality_report.json").exists()


def test_ai_model_loader_honest_not_trained_and_schema_check(tmp_path):
    try:
        load_and_verify_model_bundle(tmp_path, "lstm", ["elapsed_time_s", "altitude_m"])
        assert False, "Expected ModelNotTrainedError"
    except ModelNotTrainedError:
        pass

    mdir = tmp_path / "lstm"
    mdir.mkdir()
    (mdir / "manifest.json").write_text(json.dumps({"version": "1.0.0"}), encoding="utf-8")
    (mdir / "feature_schema.json").write_text(
        json.dumps({"input_features": ["elapsed_time_s", "altitude_m", "velocity_m_s"]}),
        encoding="utf-8",
    )
    try:
        load_and_verify_model_bundle(tmp_path, "lstm", ["elapsed_time_s"])
        assert False, "Expected SchemaCompatibilityError"
    except SchemaCompatibilityError:
        pass


def test_phase8_api_endpoints():
    with TestClient(app) as client:
        src = client.get("/api/v1/real-data/sources")
        assert src.status_code == 200
        assert len(src.json()) >= 4

        models = client.get("/api/v1/ai/models")
        assert models.status_code == 200
        assert all(m["status"] == "NOT_TRAINED" for m in models.json())

        pred = client.post(
            "/api/v1/ai/predict",
            json={"model_id": "lstm", "flight_id": "f-001", "horizon_s": 30.0},
        )
        assert pred.status_code == 503
