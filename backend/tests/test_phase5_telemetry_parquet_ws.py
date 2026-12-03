"""Phase 5 Parquet persistence, backend restart survival, and WebSocket streaming tests."""
import asyncio
import os
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from app.main import app  # noqa: E402
from app.api.v1 import simulations as sim_api  # noqa: E402
from services.telemetry.schemas import TelemetryMetadata, TelemetryRecord  # noqa: E402
from services.telemetry.storage import (  # noqa: E402
    TelemetryCorruptError,
    TelemetryNotFoundError,
    TelemetryStorageManager,
)
from services.telemetry.streaming import TelemetryPublisher, TelemetryWebSocketManager  # noqa: E402


def test_parquet_write_read_errors_and_roundtrip(tmp_path):
    mgr = TelemetryStorageManager(base_dir=str(tmp_path))
    meta = TelemetryMetadata(
        simulation_id="sim-test-1",
        vehicle_name="VYM-EDU-1",
        status="COMPLETED",
        start_time_utc="2026-12-01T00:00:00Z",
        end_time_utc="2026-12-01T00:01:00Z",
        integrator="RK45",
    )
    # Empty records rejected
    with pytest.raises(ValueError):
        mgr.save("sim-test-1", [], meta)

    records = [
        TelemetryRecord(
            simulation_id="sim-test-1",
            sequence_number=0,
            simulation_time_s=0.0,
            wall_time_utc="2026-12-01T00:00:00+00:00",
            lat_deg=13.7199,
            lon_deg=80.2304,
            altitude_m=10.0,
            speed_m_s=0.0,
            mach=0.0,
            roll_deg=0.0,
            pitch_deg=86.0,
            yaw_deg=102.0,
            total_mass_kg=16200.0,
            propellant_remaining_kg=14200.0,
            flight_phase="STAGE_1_BURN",
            thrust_n=252000.0,
            drag_n=0.0,
            dynamic_pressure_pa=0.0,
        ),
        TelemetryRecord(
            simulation_id="sim-test-1",
            sequence_number=1,
            simulation_time_s=2.0,
            wall_time_utc="2026-12-01T00:00:02+00:00",
            lat_deg=13.7201,
            lon_deg=80.2306,
            altitude_m=55.0,
            speed_m_s=45.0,
            mach=0.13,
            roll_deg=0.0,
            pitch_deg=85.5,
            yaw_deg=102.0,
            total_mass_kg=16005.0,
            propellant_remaining_kg=14005.0,
            flight_phase="STAGE_1_BURN",
            thrust_n=253000.0,
            drag_n=120.0,
            dynamic_pressure_pa=1240.0,
        ),
    ]
    pq_path = mgr.save("sim-test-1", records, meta)
    assert pq_path.exists()

    loaded_meta, loaded_recs = mgr.load("sim-test-1")
    assert loaded_meta.record_count == 2
    assert loaded_recs[0].simulation_time_s == 0.0
    assert loaded_recs[1].altitude_m == 55.0

    # Missing file
    with pytest.raises(TelemetryNotFoundError):
        mgr.load("does-not-exist")

    # Corrupt file
    pq_path.write_bytes(b"NOT_A_PARQUET_FILE")
    with pytest.raises(TelemetryCorruptError):
        mgr.load("sim-test-1")


def test_simulation_survives_cache_clear_restart_and_websocket_replay():
    with TestClient(app) as client:
        # 1. Create simulation (persisted to Parquet)
        resp = client.post(
            "/api/v1/simulations",
            json={
                "vehicle_name": "VYM-EDU-1 (Educational 6-DOF Reference)",
                "duration_s": 40.0,
                "integrator": "RK45",
                "sample_dt_s": 5.0,
            },
        )
        assert resp.status_code == 201
        sim_id = resp.json()["simulation_id"]

        # 2. Simulate backend restart by clearing the optional in-memory read cache
        sim_api._SIMULATION_CACHE.clear()

        # 3. Verify GET results, telemetry REST, metadata, and Parquet download work from disk
        res_resp = client.get(f"/api/v1/simulations/{sim_id}/results")
        assert res_resp.status_code == 200
        assert len(res_resp.json()["samples"]) >= 8

        tel_resp = client.get(f"/api/v1/telemetry/{sim_id}")
        assert tel_resp.status_code == 200
        assert tel_resp.json()["total_records"] >= 8

        meta_resp = client.get(f"/api/v1/telemetry/{sim_id}/metadata")
        assert meta_resp.status_code == 200
        assert meta_resp.json()["simulation_id"] == sim_id

        dl_resp = client.get(f"/api/v1/telemetry/{sim_id}/download")
        assert dl_resp.status_code == 200
        assert dl_resp.content[:4] == b"PAR1"  # Parquet magic bytes

        # 4. WebSocket historical replay for completed simulation
        with client.websocket_connect(f"/ws/telemetry/{sim_id}") as ws:
            first = ws.receive_json()
            assert first["event_type"] == "HISTORICAL_REPLAY"
            assert first["stream_mode"] == "HISTORICAL_REPLAY"
            seqs = []
            while True:
                msg = ws.receive_json()
                if msg["event_type"] == "TELEMETRY_UPDATE":
                    seqs.append(msg["sequence_number"])
                elif msg["event_type"] == "SIMULATION_COMPLETED":
                    break
            assert seqs == list(range(len(seqs)))

        # 5. WebSocket invalid simulation ID returns ERROR frame and closes
        with client.websocket_connect("/ws/telemetry/invalid-sim-id") as ws_bad:
            err_msg = ws_bad.receive_json()
            assert err_msg["event_type"] == "ERROR"


def test_websocket_bounded_queue_backpressure():
    mgr = TelemetryWebSocketManager(queue_capacity=8)
    q = mgr.subscribe("live-backpressure")
    pub = TelemetryPublisher(mgr)

    for i in range(25):
        mgr.publish_nowait("live-backpressure", {"sequence_number": i, "event_type": "TELEMETRY_UPDATE"})

    assert q.qsize() == 8  # Bounded; never grows beyond capacity
    oldest = q.get_nowait()
    assert oldest["sequence_number"] == 17  # Oldest frames dropped cleanly
    assert pub is not None
