"""Backend smoke tests for VYOMASTRA Phase 1/2 initialization."""
import os
import sys
from pathlib import Path

# Ensure backend root is on sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def test_health_endpoint():
    with TestClient(app) as client:
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["service"] == "VYOMASTRA"
        assert data["database"]["status"] == "connected"


def test_system_status_honest_defaults():
    with TestClient(app) as client:
        resp = client.get("/api/v1/system/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["simulation_engine_status"] == "SIMULATION ENGINE: READY (6-DOF RK45/DOP853)"
        assert data["ai_model_status"] == "AI MODEL: NOT TRAINED"


def test_vehicle_presets_seeded():
    with TestClient(app) as client:
        resp = client.get("/api/v1/vehicles")
        assert resp.status_code == 200
        vehicles = resp.json()
        assert len(vehicles) >= 5
        for v in vehicles:
            if v["category"] == "EDUCATIONAL_PRESET":
                assert v["is_complete_6dof_model"] is False
                assert len(v["unavailable_parameters"]) > 0
            elif v["category"] == "EDUCATIONAL_SYNTHETIC":
                assert v["is_complete_6dof_model"] is True


def test_mission_crud_lifecycle():
    with TestClient(app) as client:
        payload = {
            "mission_identifier": "VYM-SMOKE-001",
            "name": "Smoke Test LEO Mission",
            "mission_type": "LEO",
            "vehicle_name": "PSLV (Reference Preset)",
            "launch_site_name": "Satish Dhawan Space Centre (SDSC)",
            "latitude_deg": 13.7199,
            "longitude_deg": 80.2304,
            "launch_altitude_m": 10.0,
            "launch_azimuth_deg": 102.0,
            "launch_datetime_utc": "2026-12-15T04:30:00Z",
            "target_orbit_type": "LEO",
            "target_altitude_km": 450.0,
            "target_inclination_deg": 45.0,
            "target_eccentricity": 0.0,
            "payload_mass_kg": 1200.0,
            "simulation_duration_s": 600.0,
            "simulation_mode": "6-DOF",
        }
        create_resp = client.post("/api/v1/missions", json=payload)
        assert create_resp.status_code == 201
        created = create_resp.json()
        mission_id = created["id"]

        get_resp = client.get(f"/api/v1/missions/{mission_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["mission_identifier"] == "VYM-SMOKE-001"

        del_resp = client.delete(f"/api/v1/missions/{mission_id}")
        assert del_resp.status_code == 204
