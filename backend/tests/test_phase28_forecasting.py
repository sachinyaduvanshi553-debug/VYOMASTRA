import pytest
import json
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def valid_telemetry():
    return [
        {
            "elapsed_time_s": i / 30.0,
            "altitude_m": 1000 + 250 * (i / 30.0),
            "velocity_m_s": 300 + 5 * (i / 30.0),
        }
        for i in range(60)
    ]


def make_payload(telemetry):
    return {
        "flight_id": "PHASE28_VALIDATION_TEST",
        "telemetry": telemetry,
    }


def test_forecast_health():
    response = client.get("/api/v1/forecast/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_forecast_metadata():
    response = client.get("/api/v1/forecast/metadata")
    assert response.status_code == 200
    assert "1s" in response.json()["models"]
    assert "5s" in response.json()["models"]


def test_combined_forecast():
    response = client.post(
        "/api/v1/forecast",
        json=make_payload(valid_telemetry()),
    )

    assert response.status_code == 200

    forecasts = response.json()["forecasts"]
    assert "1s" in forecasts
    assert "5s" in forecasts


def test_individual_horizon_forecasts():
    payload = make_payload(valid_telemetry())

    for horizon in ["1s", "5s"]:
        response = client.post(
            f"/api/v1/forecast/{horizon}",
            json=payload,
        )
        assert response.status_code == 200
        assert horizon in response.json()["forecasts"]


def test_rejects_insufficient_observations():
    telemetry = valid_telemetry()[:59]

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_negative_altitude():
    telemetry = valid_telemetry()
    telemetry[30]["altitude_m"] = -10

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_negative_velocity():
    telemetry = valid_telemetry()
    telemetry[30]["velocity_m_s"] = -10

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_timestamp_gap():
    telemetry = valid_telemetry()
    telemetry[30]["elapsed_time_s"] += 1.0

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_non_increasing_timestamps():
    telemetry = valid_telemetry()
    telemetry[30]["elapsed_time_s"] = telemetry[29]["elapsed_time_s"]

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_missing_required_field():
    telemetry = valid_telemetry()
    del telemetry[0]["altitude_m"]

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422


def test_rejects_non_finite_values():
    telemetry = valid_telemetry()
    telemetry[30]["altitude_m"] = float("nan")

    response = client.post(
        "/api/v1/forecast",
        content=json.dumps(
            make_payload(telemetry),
            allow_nan=True,
        ),
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422


def test_rejects_extra_fields():
    telemetry = valid_telemetry()
    telemetry[0]["unexpected_field"] = 123

    response = client.post(
        "/api/v1/forecast",
        json=make_payload(telemetry),
    )

    assert response.status_code == 422
