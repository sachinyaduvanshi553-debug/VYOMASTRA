"""Phase 4 comprehensive scientific validation and API integration tests."""
import os
import sys
from pathlib import Path
import numpy as np
import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from services.physics_engine.core import (  # noqa: E402
    RigidBodyState,
    ecef_to_eci,
    ecef_to_geodetic,
    eci_to_ecef,
    geodetic_to_ecef,
    quat_normalize,
    quat_to_rot_matrix,
)
from services.physics_engine.dynamics import (  # noqa: E402
    compute_rotational_derivatives,
    compute_translational_derivatives,
)
from services.physics_engine.environment import EnvironmentConfig  # noqa: E402
from services.physics_engine.forces import (  # noqa: E402
    compute_aerodynamic_forces_moments,
    compute_gravity_acceleration_eci,
    evaluate_stage_propulsion,
)
from services.physics_engine.integration import IntegratorSettings, integrate_ode  # noqa: E402
from services.physics_engine.simulation import (  # noqa: E402
    MissionLaunchConfig,
    SolverConfig,
    run_simulation,
)
from services.physics_engine.validation import (  # noqa: E402
    validate_simulation_result,
    verify_constant_velocity_motion,
    verify_principal_axis_rotation,
)
from services.physics_engine.vehicle import (  # noqa: E402
    AeroParameters,
    compute_cylinder_inertia_tensor,
    get_vym_edu_1,
    validate_inertia_tensor,
)


# A. Translational Validation
def test_translational_zero_force_and_constant_velocity():
    v0 = np.array([120.0, -45.0, 30.0], dtype=np.float64)
    err = verify_constant_velocity_motion(v0, duration_s=10.0)
    assert err < 1e-9


def test_translational_constant_acceleration_and_uniform_gravity():
    t_eval = np.linspace(0.0, 5.0, 6)
    y0 = np.zeros(6, dtype=np.float64)
    mass = 100.0
    f_const = np.array([0.0, 0.0, -9.80665 * mass], dtype=np.float64)

    def rhs(_t: float, y: np.ndarray) -> np.ndarray:
        dr, dv = compute_translational_derivatives(y[3:6], f_const, mass)
        return np.concatenate((dr, dv))

    sol = integrate_ode(rhs, (0.0, 5.0), y0, t_eval, IntegratorSettings(method="DOP853"))
    expected_z = 0.5 * (-9.80665) * (t_eval**2)
    assert np.max(np.abs(sol.y[2, :] - expected_z)) < 1e-8


# B. Rotational Validation
def test_rotational_zero_angular_velocity_preserves_identity():
    q0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)
    omega0 = np.zeros(3, dtype=np.float64)
    inertia = np.diag([10.0, 20.0, 20.0])
    dq, domega = compute_rotational_derivatives(q0, omega0, inertia, np.zeros(3))
    assert np.allclose(dq, 0.0)
    assert np.allclose(domega, 0.0)


def test_rotational_principal_axis_and_quaternion_norm():
    norm_err = verify_principal_axis_rotation(omega_z=0.5, duration_s=4.0)
    assert norm_err < 1e-7


def test_state_vector_pack_unpack_and_eci_ecef_roundtrip():
    r_ecef = geodetic_to_ecef(13.7199, 80.2304, 100.0)
    r_eci = ecef_to_eci(r_ecef, 250.0)
    assert abs(np.linalg.norm(r_eci) - np.linalg.norm(r_ecef)) < 1e-6
    r_ecef_back = eci_to_ecef(r_eci, 250.0)
    assert np.allclose(r_ecef, r_ecef_back, atol=1e-6)
    lat, lon, alt = ecef_to_geodetic(r_ecef_back)
    assert abs(lat - 13.7199) < 1e-6
    assert abs(lon - 80.2304) < 1e-6
    assert abs(alt - 100.0) < 1e-3

    state = RigidBodyState(
        t_s=1.0,
        r_eci_m=r_eci,
        v_eci_m_s=np.zeros(3),
        q_body_to_eci=quat_normalize(np.array([2.0, 0.0, 0.0, 0.0])),
        omega_body_rad_s=np.zeros(3),
        total_mass_kg=1000.0,
        propellant_remaining_kg=500.0,
    )
    vec = state.to_vector()
    restored = RigidBodyState.from_vector(1.0, vec, 1000.0, 500.0)
    assert abs(np.linalg.norm(restored.q_body_to_eci) - 1.0) < 1e-12


# C. Force Validation
def test_zero_aerodynamic_velocity_gives_zero_aero_force():
    r_eci = np.array([6378137.0, 0.0, 0.0], dtype=np.float64)
    # Co-rotating velocity matching atmosphere
    v_eci = np.cross(np.array([0.0, 0.0, 7.2921159e-5]), r_eci)
    f_aero, m_aero, q_dyn, mach, drag = compute_aerodynamic_forces_moments(
        r_eci,
        v_eci,
        quat_to_rot_matrix(np.array([1.0, 0.0, 0.0, 0.0])),
        np.zeros(3),
        rho_kg_m3=1.225,
        speed_of_sound_m_s=340.3,
        cfg=AeroParameters(reference_area_m2=1.131, reference_length_m=16.5),
    )
    assert np.allclose(f_aero, 0.0)
    assert np.allclose(m_aero, 0.0)
    assert q_dyn == 0.0 and mach == 0.0 and drag == 0.0


def test_gravity_direction_and_propulsion_mass_variation():
    r_eci = np.array([6500000.0, 0.0, 0.0], dtype=np.float64)
    g = compute_gravity_acceleration_eci(r_eci, model="CENTRAL")
    assert g[0] < -9.0 and abs(g[1]) < 1e-12 and abs(g[2]) < 1e-12

    veh = get_vym_edu_1(payload_mass_kg=150.0)
    assert veh.parameter_source == "SYNTHETIC_EDUCATIONAL_MODEL"
    assert veh.operational_vehicle is False
    assert veh.flight_certified is False

    p_start = evaluate_stage_propulsion(0.0, veh.stages, veh.payload_mass_kg, 101325.0)
    p_mid = evaluate_stage_propulsion(60.0, veh.stages, veh.payload_mass_kg, 5000.0)
    p_coast = evaluate_stage_propulsion(300.0, veh.stages, veh.payload_mass_kg, 0.0)
    assert p_start.engine_active is True
    assert p_mid.total_mass_kg < p_start.total_mass_kg
    assert p_coast.engine_active is False
    assert p_coast.propellant_remaining_kg == 0.0


# D. Numerical Validation & Error Rejection
def test_invalid_inputs_and_non_finite_rejection():
    with pytest.raises(ValueError):
        compute_cylinder_inertia_tensor(-10.0, 0.5, 5.0)
    with pytest.raises(ValueError):
        validate_inertia_tensor(np.diag([10.0, -1.0, 10.0]))
    with pytest.raises(ValueError):
        integrate_ode(
            lambda _t, y: y,
            (0.0, 1.0),
            np.array([np.nan, 0.0]),
            np.array([0.0, 1.0]),
            IntegratorSettings(),
        )


# E. Reproducibility & Full Validation
def test_reproducible_simulation_and_validation_checks():
    veh = get_vym_edu_1(150.0)
    mission = MissionLaunchConfig()
    env = EnvironmentConfig()
    solver = SolverConfig(duration_s=100.0, integrator="RK45", sample_dt_s=5.0)

    res1 = run_simulation(mission, veh, env, solver)
    res2 = run_simulation(mission, veh, env, solver)
    assert res1.summary == res2.summary
    assert res1.samples == res2.samples

    val = validate_simulation_result(res1)
    assert val["valid"] is True
    assert all(val["checks"].values())


# F. Phase 4 Stateful Simulation API Endpoints
def test_phase4_simulation_lifecycle_endpoints():
    with TestClient(app) as client:
        create_resp = client.post(
            "/api/v1/simulations",
            json={
                "vehicle_name": "VYM-EDU-1 (Educational 6-DOF Reference)",
                "duration_s": 120.0,
                "integrator": "DOP853",
                "sample_dt_s": 2.0,
            },
        )
        assert create_resp.status_code == 201
        meta = create_resp.json()
        sim_id = meta["simulation_id"]
        assert meta["status"] == "COMPLETED"
        assert meta["data_category"] == "PHYSICS_SIMULATED"
        assert len(meta["warnings"]) >= 1

        get_meta = client.get(f"/api/v1/simulations/{sim_id}")
        assert get_meta.status_code == 200
        assert get_meta.json()["simulation_id"] == sim_id

        get_res = client.get(f"/api/v1/simulations/{sim_id}/results")
        assert get_res.status_code == 200
        res_body = get_res.json()
        assert len(res_body["samples"]) > 10
        first = res_body["samples"][0]
        assert "r_eci_m" in first and "q_body_to_eci" in first and "f_gravity_eci_n" in first

        val_resp = client.post(f"/api/v1/simulations/{sim_id}/validate")
        assert val_resp.status_code == 200
        assert val_resp.json()["valid"] is True

        missing_resp = client.get("/api/v1/simulations/non-existent-id")
        assert missing_resp.status_code == 404
