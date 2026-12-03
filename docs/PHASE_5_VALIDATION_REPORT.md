# VYOMASTRA — Phase 5 Validation Report

**Validation Date:** 2026-12-03
**Installed Stack:** Python `3.11.0`, `numpy==2.1.3`, `scipy==1.14.1`, `pandas==2.2.3`, `pyarrow==18.1.0`, `pytest==8.3.4`

---

## 1. Backend Test Suite (`pytest tests\ -v`) — **28/28 PASSED** (22.27s)

### Atmospheric Data & Wind Coupling (`tests/test_phase5_atmosphere.py`) — 5/5 PASSED
1. `test_atmospheric_unit_conversions` — **PASSED** (geopotential ↔ geometric, hPa → Pa, °C → K, meteorological wind direction → ENU `(u, v)`, moist air density)
2. `test_profile_sorting_dedup_missing_and_invalid_bounds` — **PASSED**
3. `test_vertical_interpolation_and_out_of_range_fallback` — **PASSED** (log-pressure + linear temp/wind + US76 out-of-range fallback)
4. `test_mocked_era5_gfs_igra_providers_and_error_handling` — **PASSED** (mocked HTTP payloads & timeouts; unconfigured ERA5 raises `ProviderConfigurationError`; corrupt IGRA rejected)
5. `test_wind_enu_to_eci_coupling_in_6dof_simulation` — **PASSED** (35 m/s ENU→ECI wind measurably alters 6-DOF downrange trajectory without double-counting Earth rotation)

### Parquet Persistence & WebSocket Streaming (`tests/test_phase5_telemetry_parquet_ws.py`) — 3/3 PASSED
6. `test_parquet_write_read_errors_and_roundtrip` — **PASSED** (PyArrow write/read round-trip, empty dataset rejection, missing/corrupt file errors)
7. `test_simulation_survives_cache_clear_restart_and_websocket_replay` — **PASSED** (clears `_SIMULATION_CACHE`, verifies disk reload via `/simulations/{id}/results`, `/telemetry/{id}`, `/metadata`, `/download` Parquet magic bytes `PAR1`, and `/ws/telemetry/{id}` historical replay sequence ordering + `4404` error frame on invalid ID)
8. `test_websocket_bounded_queue_backpressure` — **PASSED** (bounded `maxsize=8` queue drops oldest frames under slow consumer)

### Existing Phase 4 & Smoke Regression (`test_phase4_validation.py`, `test_physics_6dof.py`, `test_smoke.py`) — 20/20 PASSED

## 2. Frontend Checks (`npm run test` & `npm run build`)
- **Vitest**: **1/1 PASSED** (`src/App.test.tsx`).
- **Build (`tsc -b && vite build`)**: **PASSED** (0 errors, Cesium assets copied).

## 3. Live External Provider Verification Status
- **ERA5**: Code implemented & mocked-tested; **LIVE CONNECTION NOT CONFIGURED** (`COPERNICUS_CDS_API_KEY` unset).
- **NOAA GFS**: Code implemented & mocked-tested; live NOMADS binary GRIB2 requires `eccodes` + `cfgrib` (not installed).
- **NOAA IGRA v2**: Code implemented & mocked-tested; live network archive download not invoked during offline test suite.
