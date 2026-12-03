"""Phase 5 atmospheric profile, provider (mocked), and 6-DOF wind-coupling tests."""
import os
import sys
from pathlib import Path
from unittest.mock import patch
import httpx
import numpy as np
import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vyomastra.db")

from services.atmospheric_data.processing import (  # noqa: E402
    build_validated_profile,
    celsius_to_kelvin,
    compute_moist_air_density,
    geopotential_to_geometric_m,
    haversine_distance_km,
    hpa_to_pa,
    interpolate_profile_at_altitude,
    wind_speed_dir_to_uv,
)
from services.atmospheric_data.providers import (  # noqa: E402
    ERA5Provider,
    IGRAProvider,
    NOAAGFSProvider,
    ProviderConfigurationError,
    ProviderFetchError,
)
from services.atmospheric_data.schemas import AtmosphericLevel, AtmosphericMetadata  # noqa: E402
from services.physics_engine.environment import EnvironmentConfig, evaluate_environment  # noqa: E402
from services.physics_engine.environment.atmosphere import us_standard_atmosphere_1976  # noqa: E402
from services.physics_engine.simulation import MissionLaunchConfig, SolverConfig, run_simulation  # noqa: E402
from services.physics_engine.vehicle import get_vym_edu_1  # noqa: E402


def test_atmospheric_unit_conversions():
    assert abs(geopotential_to_geometric_m(0.0)) < 1e-12
    assert geopotential_to_geometric_m(10000.0) > 10000.0
    assert hpa_to_pa(1013.25) == 101325.0
    assert abs(celsius_to_kelvin(15.0) - 288.15) < 1e-6

    # Wind FROM 270 deg (West) at 10 m/s => blowing +East (u=+10, v~0)
    u, v = wind_speed_dir_to_uv(10.0, 270.0)
    assert abs(u - 10.0) < 1e-6 and abs(v) < 1e-6

    rho = compute_moist_air_density(101325.0, 288.15, relative_humidity_pct=50.0)
    assert 1.20 < rho < 1.24


def test_profile_sorting_dedup_missing_and_invalid_bounds():
    meta = AtmosphericMetadata(
        data_type="USER_UPLOADED",
        provider="Test",
        dataset_identifier="test",
        data_source="test",
        timestamp_utc="2026-12-01T00:00:00Z",
        retrieval_timestamp_utc="2026-12-01T00:00:00Z",
        latitude_deg=13.7,
        longitude_deg=80.2,
    )
    levels = [
        AtmosphericLevel(altitude_m=5000.0, temperature_k=260.0, pressure_pa=54000.0, wind_u_m_s=12.0),
        AtmosphericLevel(altitude_m=0.0, temperature_k=300.0, pressure_pa=101325.0),
        AtmosphericLevel(altitude_m=0.1, wind_u_m_s=5.0, wind_v_m_s=-2.0),  # duplicate near 0m
        AtmosphericLevel(altitude_m=-9999.0, temperature_k=250.0),  # out-of-bounds altitude
        AtmosphericLevel(altitude_m=1000.0, temperature_k=999.0, pressure_pa=90000.0),  # invalid temp
    ]
    prof = build_validated_profile(levels, meta)
    assert len(prof.levels) == 3
    assert prof.levels[0].altitude_m == 0.0
    assert prof.levels[0].wind_u_m_s == 5.0  # merged duplicate
    assert prof.levels[1].temperature_k is None  # invalid temp preserved as missing
    assert "wind_uv" in prof.missing_fields_summary


def test_vertical_interpolation_and_out_of_range_fallback():
    meta = AtmosphericMetadata(
        data_type="USER_UPLOADED",
        provider="Test",
        dataset_identifier="test",
        data_source="test",
        timestamp_utc="2026-12-01T00:00:00Z",
        retrieval_timestamp_utc="2026-12-01T00:00:00Z",
        latitude_deg=13.7,
        longitude_deg=80.2,
    )
    prof = build_validated_profile(
        [
            AtmosphericLevel(altitude_m=0.0, temperature_k=300.0, pressure_pa=100000.0, wind_u_m_s=0.0, wind_v_m_s=0.0),
            AtmosphericLevel(altitude_m=10000.0, temperature_k=220.0, pressure_pa=26500.0, wind_u_m_s=20.0, wind_v_m_s=10.0),
        ],
        meta,
    )
    mid = interpolate_profile_at_altitude(prof, 5000.0, us_standard_atmosphere_1976)
    assert not mid.used_fallback
    assert abs(mid.temperature_k - 260.0) < 1e-6
    assert abs(mid.wind_u_m_s - 10.0) < 1e-6
    assert 40000.0 < mid.pressure_pa < 60000.0  # log-pressure interpolation

    high = interpolate_profile_at_altitude(prof, 50000.0, us_standard_atmosphere_1976)
    assert high.used_fallback
    assert high.quality_flag == "OUT_OF_RANGE_US76_FALLBACK"
    assert high.wind_u_m_s == 0.0


def test_mocked_era5_gfs_igra_providers_and_error_handling():
    # ERA5 unconfigured raises ProviderConfigurationError
    era5_unconf = ERA5Provider(cds_api_key="")
    assert era5_unconf.get_status().status == "ERA5 PROVIDER: NOT CONFIGURED"
    with pytest.raises(ProviderConfigurationError):
        era5_unconf.retrieve_profile(13.7, 80.2, "2026-12-01T00:00:00Z")

    # ERA5 payload parsing
    era5_conf = ERA5Provider(cds_api_key="dummy-test-key")
    prof_era5 = era5_conf.parse_era5_payload(
        {
            "levels": [
                {"pressure_hpa": 1000, "geopotential_m2_s2": 1000.0, "temperature_k": 298.0, "u_wind_m_s": 3.0, "v_wind_m_s": -1.0},
                {"pressure_hpa": 500, "geopotential_m2_s2": 55000.0, "temperature_k": 265.0, "u_wind_m_s": 14.0, "v_wind_m_s": 2.0},
            ]
        },
        13.7,
        80.2,
        "2026-12-01T00:00:00Z",
    )
    assert prof_era5.metadata.data_type == "HISTORICAL_REANALYSIS"
    assert len(prof_era5.levels) == 2

    # NOAA GFS payload parsing + HTTP timeout test
    gfs = NOAAGFSProvider()
    prof_gfs = gfs.parse_gfs_payload(
        {
            "valid_time_utc": "2026-12-01T06:00:00Z",
            "forecast_cycle_utc": "2026-12-01T00:00:00Z",
            "forecast_lead_hours": 6,
            "levels": [
                {"pressure_hpa": 1000, "geopotential_height_m": 110.0, "temperature_k": 300.0, "u_wind_m_s": 4.0, "v_wind_m_s": 1.0},
                {"pressure_hpa": 250, "geopotential_height_m": 10500.0, "temperature_k": 225.0, "u_wind_m_s": 30.0, "v_wind_m_s": -5.0},
            ],
        },
        13.7,
        80.2,
    )
    assert prof_gfs.metadata.data_type == "NUMERICAL_WEATHER_PREDICTION"
    assert prof_gfs.metadata.forecast_lead_hours == 6

    with patch("httpx.Client.get", side_effect=httpx.TimeoutException("timeout")):
        with pytest.raises(ProviderFetchError):
            gfs.retrieve_profile(13.7, 80.2, "2026-12-01T00:00:00Z")

    # IGRA sounding text parsing + corrupt header rejection
    igra = IGRAProvider()
    sample_igra = (
        "#INM00043279 2026 12 01 00 0000 3 nnnn\n"
        "21 0 100800 15 295 750 270 50\n"
        "10 0 85000 1500 205 600 250 110\n"
        "10 0 50000 5800 -55 -9999 260 220\n"
    )
    prof_igra = igra.parse_igra_sounding_text(
        sample_igra, 13.7199, 80.2304, station_lat_deg=13.0, station_lon_deg=80.18
    )
    assert prof_igra.metadata.data_type == "RADIOSONDE_OBSERVATION"
    assert prof_igra.metadata.station_distance_km is not None
    assert abs(prof_igra.metadata.station_distance_km - haversine_distance_km(13.7199, 80.2304, 13.0, 80.18)) < 0.1
    assert prof_igra.levels[2].relative_humidity_pct is None  # -9999 preserved as missing

    with pytest.raises(ProviderFetchError):
        igra.parse_igra_sounding_text("CORRUPT DATA WITHOUT HEADER", 13.7, 80.2)


def test_wind_enu_to_eci_coupling_in_6dof_simulation():
    meta = AtmosphericMetadata(
        data_type="USER_UPLOADED",
        provider="Constant Wind Test",
        dataset_identifier="wind-test",
        data_source="Synthetic Wind Test",
        timestamp_utc="2026-12-01T00:00:00Z",
        retrieval_timestamp_utc="2026-12-01T00:00:00Z",
        latitude_deg=13.7199,
        longitude_deg=80.2304,
    )
    wind_prof = build_validated_profile(
        [
            AtmosphericLevel(altitude_m=0.0, temperature_k=288.15, pressure_pa=101325.0, wind_u_m_s=35.0, wind_v_m_s=0.0),
            AtmosphericLevel(altitude_m=40000.0, temperature_k=250.35, pressure_pa=287.0, wind_u_m_s=35.0, wind_v_m_s=0.0),
        ],
        meta,
    )

    # Verify ENU->ECI wind transformation preserves magnitude
    env_state = evaluate_environment(1000.0, EnvironmentConfig(atmospheric_profile=wind_prof), lat_deg=13.7199, lon_deg=80.2304, t_s=10.0)
    assert abs(float(np.linalg.norm(env_state.wind_eci_m_s)) - 35.0) < 1e-6

    veh = get_vym_edu_1(150.0)
    mission = MissionLaunchConfig(latitude_deg=13.7199, longitude_deg=80.2304, launch_elevation_deg=85.0)
    solver = SolverConfig(duration_s=60.0, integrator="RK45", sample_dt_s=5.0)

    res_nowind = run_simulation(mission, veh, EnvironmentConfig(), solver)
    res_wind = run_simulation(mission, veh, EnvironmentConfig(atmospheric_profile=wind_prof), solver)

    # Strong 35 m/s crosswind must measurably alter trajectory downrange/altitude vs zero-wind
    lon_diff = abs(res_wind.samples[-1]["lon_deg"] - res_nowind.samples[-1]["lon_deg"])
    assert lon_diff > 1e-4
    assert res_wind.samples[0]["wind_u_m_s"] == 35.0
