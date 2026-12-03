"""Phase 7 AI trajectory dataset generation, leakage, Parquet, and API tests."""
import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from app.main import app  # noqa: E402
from services.dataset_generation.generation import generate_scenarios  # noqa: E402
from services.dataset_generation.processing import generate_multi_horizon_windows  # noqa: E402
from services.dataset_generation.schemas import DatasetGenerationConfig  # noqa: E402
from services.dataset_generation.service import DatasetGenerationService  # noqa: E402
from services.dataset_generation.storage import read_split_dataframe  # noqa: E402
from services.dataset_generation.validation import check_split_leakage  # noqa: E402


def test_reproducible_scenario_generation():
    cfg = DatasetGenerationConfig(dataset_name="repro_test", scenario_count=6, dataset_seed=123)
    s1 = generate_scenarios("ds1", cfg)
    s2 = generate_scenarios("ds1", cfg)
    assert len(s1) == 6
    assert [(x.scenario_seed, x.launch_elevation_deg, x.payload_mass_kg) for x in s1] == [
        (x.scenario_seed, x.launch_elevation_deg, x.payload_mass_kg) for x in s2
    ]


def test_pilot_dataset_generation_windows_leakage_and_restart_persistence(tmp_path):
    svc = DatasetGenerationService(base_dir=str(tmp_path))
    cfg = DatasetGenerationConfig(
        dataset_name="pilot_v1",
        scenario_count=5,
        duration_s=50.0,
        sample_dt_s=2.0,
        input_history_s=6.0,
        prediction_horizons_s=[10.0, 20.0],
        dataset_seed=42,
    )
    job = svc.create_job(cfg)
    meta = svc.execute_job(job.dataset_id, cfg)

    assert meta.job_status == "COMPLETED"
    assert meta.validation_status == "VALIDATED"
    assert meta.total_samples > 100
    assert meta.size_bytes > 0

    train_df = read_split_dataframe(str(tmp_path), meta.dataset_id, "train")
    val_df = read_split_dataframe(str(tmp_path), meta.dataset_id, "validation")
    test_df = read_split_dataframe(str(tmp_path), meta.dataset_id, "test")

    ok_leak, errs = check_split_leakage(train_df, val_df, test_df)
    assert ok_leak, f"Unexpected leakage: {errs}"

    # Multi-horizon window generation on a single scenario
    scen_id = train_df["scenario_id"].iloc[0]
    x_win, y_dict, w_count = generate_multi_horizon_windows(
        train_df[train_df["scenario_id"] == scen_id],
        input_history_s=6.0,
        prediction_horizons_s=[10.0, 20.0],
    )
    assert w_count > 0
    assert x_win.shape[0] == w_count
    assert y_dict[10.0].shape[0] == w_count

    # Simulate restart: new service instance discovers dataset from disk
    svc_restarted = DatasetGenerationService(base_dir=str(tmp_path))
    listed = svc_restarted.list_datasets()
    assert any(d.dataset_id == meta.dataset_id for d in listed)
    qual = svc_restarted.get_quality(meta.dataset_id)
    assert qual["leakage_free"] is True
    assert qual["numerical_quality"]["valid"] is True


def test_dataset_api_endpoints_and_incomplete_vehicle_rejection():
    with TestClient(app) as client:
        bad = client.post(
            "/api/v1/datasets/generate",
            json={"dataset_name": "bad", "vehicle_name": "PSLV (Reference Preset)", "scenario_count": 3},
        )
        assert bad.status_code == 422

        ok = client.post(
            "/api/v1/datasets/generate",
            json={
                "dataset_name": "api_pilot",
                "vehicle_name": "VYM-EDU-1 (Educational 6-DOF Reference)",
                "scenario_count": 4,
                "duration_s": 40.0,
                "sample_dt_s": 2.0,
                "input_history_s": 6.0,
                "prediction_horizons_s": [10.0],
                "dataset_seed": 7,
            },
        )
        assert ok.status_code == 202
        ds_id = ok.json()["dataset_id"]

        # TestClient runs BackgroundTasks synchronously before returning
        meta_resp = client.get(f"/api/v1/datasets/{ds_id}/metadata")
        assert meta_resp.status_code == 200
        assert meta_resp.json()["job_status"] == "COMPLETED"

        qual_resp = client.get(f"/api/v1/datasets/{ds_id}/quality")
        assert qual_resp.status_code == 200
        assert qual_resp.json()["leakage_free"] is True

        splits_resp = client.get(f"/api/v1/datasets/{ds_id}/splits")
        assert splits_resp.status_code == 200
        assert splits_resp.json()["leakage_free"] is True

        dl_resp = client.get(f"/api/v1/datasets/{ds_id}/download?split=train")
        assert dl_resp.status_code == 200
        assert dl_resp.content[:4] == b"PAR1"
