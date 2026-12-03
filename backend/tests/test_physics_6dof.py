"""Scientific validation and API integration tests for the 6-DOF Physics Engine."""
import os
import sys
from pathlib import Path
import numpy as np

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from services.physics_engine.atmosphere import us_standard_atmosphere_1976  # noqa: E402
from services.physics_engine.frames import (  # noqa: E402
    ecef_to_geodetic,
    geodetic_to_ecef,
    launch_attitude_quaternion,
    quat_to_rot_matrix,
    rot_matrix_to_quat,
)
from services.physics_engine import AeroConfig, SimulationConfig, StageSpec, run_6dof_simulation  # noqa: E402


def test_geodetic_ecef_roundtrip():
    for lat, lon, alt in [(13.7199, 80.2304, 10.0), (28.5618, -80.5772, 3.0), (-39.2615, 177.8649, 104.0)]:
        ecef = geodetic_to_ecef(lat, lon, alt)
        lat2, lon2, alt2 = ecef_to_geodetic(ecef)
        assert abs(lat2 - lat) < 1e-6
        assert abs(lon2 - lon) < 1e-6
        assert abs(alt2 - alt) < 1e-3


def test_quaternion_orthogonality_and_roundtrip():
    q = launch_attitude_quaternion(13.7199, 80.2304, azimuth_deg=102.0, elevation_deg=87.0)
    assert abs(np.linalg.norm(q) - 1.0) < 1e-12
    r = quat_to_rot_matrix(q)
    assert np.allclose(r.T @ r, np.eye(3), atol=1e-12)
    assert abs(np.linalg.det(r) - 1.0) < 1e-12
    q2 = rot_matrix_to_quat(r)
    assert abs(abs(np.dot(q, q2)) - 1.0) < 1e-12


def test_us_standard_atmosphere_1976():
    t0, p0, rho0, a0 = us_standard_atmosphere_1976(0.0)
    assert abs(t0 - 288.15) < 1e-2
    assert abs(p0 - 101325.0) < 1.0
    assert abs(rho0 - 1.225) < 1e-3
    assert abs(a0 - 340.29) < 0.2

    t11, p11, _, _ = us_standard_atmosphere_1976(11019.0)  # ~11 km geopotential
    assert abs(t11 - 216.65) < 0.2
    assert abs(p11 - 22632.0) < 100.0


def test_analytical_free_fall_vs_6dof():
    """Zero-thrust, zero-drag drop from 10 km for 10 s must match 0.5*g*t^2."""
    cfg = SimulationConfig(
        latitude_deg=0.0,
        longitude_deg=0.0,
        launch_altitude_m=10000.0,
        launch_azimuth_deg=90.0,
        launch_elevation_deg=90.0,
        payload_mass_kg=500.0,
        duration_s=10.0,
        integrator="DOP853",
        sample_dt_s=1.0,
        include_j2=False,
    )
    aero_zero = AeroConfig(
        reference_area_m2=0.0,
        reference_length_m=1.0,
        cd_subsonic=0.0,
        cd_transonic_peak=0.0,
        cd_supersonic=0.0,
        cn_alpha=0.0,
        damping_coeff=0.0,
    )
    res = run_6dof_simulation(cfg, stages=[], aero_cfg=aero_zero)
    alt_start = res["samples"][0]["altitude_m"]
    alt_end = res["samples"][-1]["altitude_m"]
    drop_sim = alt_start - alt_end
    # At equator (lat=0, alt=10 km), central gravity g=9.767 m/s^2 minus centrifugal omega^2*r=0.034 m/s^2
    # => g_eff = 9.733 m/s^2 => 0.5 * 9.733 * 100 = 486.66 m
    assert abs(drop_sim - 486.66) < 0.5


def test_rk45_vs_dop853_convergence():
    stages = [
        StageSpec(
            stage_number=1,
            name="Edu Stage 1",
            dry_mass_kg=1350.0,
            propellant_mass_kg=11200.0,
            thrust_vac_n=285000.0,
            thrust_sl_n=252000.0,
            isp_vac_s=310.0,
            isp_sl_s=275.0,
            burn_duration_s=115.0,
        )
    ]
    aero = AeroConfig(reference_area_m2=1.131, reference_length_m=16.5)
    res_rk45 = run_6dof_simulation(
        SimulationConfig(13.7199, 80.2304, 10.0, 102.0, 87.0, 150.0, 120.0, "RK45", sample_dt_s=2.0),
        stages,
        aero,
    )
    res_dop = run_6dof_simulation(
        SimulationConfig(13.7199, 80.2304, 10.0, 102.0, 87.0, 150.0, 120.0, "DOP853", sample_dt_s=2.0),
        stages,
        aero,
    )
    apogee_diff = abs(res_rk45["summary"]["apogee_km"] - res_dop["summary"]["apogee_km"])
    assert apogee_diff / max(1e-3, res_dop["summary"]["apogee_km"]) < 0.002


def test_simulation_api_endpoint_and_incomplete_preset_rejection():
    with TestClient(app) as client:
        # 1. Incomplete preset must be rejected with 422
        bad_resp = client.post(
            "/api/v1/simulations/run",
            json={"vehicle_name": "PSLV (Reference Preset)", "duration_s": 60.0},
        )
        assert bad_resp.status_code == 422

        # 2. Complete educational model must run and return real physics output
        ok_resp = client.post(
            "/api/v1/simulations/run",
            json={
                "vehicle_name": "VYM-EDU-1 (Educational 6-DOF Reference)",
                "duration_s": 120.0,
                "integrator": "RK45",
                "sample_dt_s": 2.0,
            },
        )
        assert ok_resp.status_code == 200
        body = ok_resp.json()
        assert body["data_category"] == "PHYSICS_SIMULATED"
        assert body["summary"]["apogee_km"] > 50.0
        assert body["summary"]["max_velocity_m_s"] > 1000.0
        assert len(body["samples"]) > 10
