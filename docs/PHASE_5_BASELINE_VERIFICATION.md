# VYOMASTRA — Phase 5 Baseline Verification Report

**Verification Date:** 2026-12-03
**Verified Baseline:** Phase 4 (`backend/services/physics_engine/` + 20 passing backend tests + 1 passing Vitest + Vite build)

---

## 1. Phase 4 Verification Checklist
1. **State Representation (`core/state.py`)**: Verified 13-element vector $X = [r_{\text{ECI}}, v_{\text{ECI}}, q_{B\to I}, \omega_B]^T$ in SI units.
2. **ECI/ECEF Transformations (`core/transformations.py`)**: Verified WGS84 geodetic ↔ ECEF and ECEF ↔ ECI rotation at $\omega_\oplus = 7.2921159 \times 10^{-5}\text{ rad/s}$.
3. **Quaternion Convention**: Verified scalar-first $[q_w, q_x, q_y, q_z]$ Body-to-ECI ($v_{\text{ECI}} = R_{IB} v_{\text{body}}$) with Baumgarte norm stabilization.
4. **Atmospheric Model Interface (`environment/atmosphere.py`)**: US Standard Atmosphere 1976 (0–86 km) + exponential extension (>86 km). Only altitude is passed; no external weather/reanalysis/radiosonde profiles are wired yet.
5. **Aerodynamic Force & Relative Velocity (`forces/aerodynamic.py`)**:
   - Currently computes `v_rel_eci = v_eci_m_s - np.cross(omega_earth, r_eci_m) - v_wind`.
   - **Critical Finding for Phase 5 Coupling**: `v_wind` is expected in the **ECI frame**, whereas meteorological datasets (ERA5, NOAA GFS, IGRA) provide wind components in the **local ENU frame** (`u_east`, `v_north`, `w_up`). Therefore, Phase 5 MUST explicitly transform local ENU wind vectors through `enu_to_ecef_matrix(lat, lon)` and `ecef_to_eci(..., t_s)` before subtracting from `v_rel_eci`, and must NOT double-count `omega_earth x r_eci`.
6. **Simulation Lifecycle & API (`api/v1/simulations.py`)**:
   - Currently stores at most 25 `SimulationResult` objects in an in-memory `OrderedDict` (`_SIMULATION_STORE`).
   - **Limitation**: Results are lost on backend restart. Phase 5 replaces in-memory primary storage with durable **PyArrow Parquet** (`data/telemetry/simulation_id=<id>/part-000.parquet` + `metadata.json`).
7. **Baseline Test Status**: All 20 Phase 4 backend tests, 1 frontend Vitest test, and `tsc -b && vite build` verified passing before Phase 5 edits.
