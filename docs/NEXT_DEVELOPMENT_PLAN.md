# VYOMASTRA — Next Development Plan

## 1. Current Project Maturity
- **Completed**: Phase 0 (Inspection), Phase 1 (Initialisation), Phase 2 (Mission & Vehicle System), **Phase 3 (Scientific 6-DOF Simulation Foundation)**.
- **In Progress**: Phase 6 (3D Earth Viewport + simulated trajectory polyline & apogee marker implemented; 3D rocket mesh pending).
- **Incomplete**: Phases 4, 5, 7–12.

## 2. Next Recommended Milestone
**Phase 4 & Phase 5: Environment/Atmospheric Profiles & WebSocket Telemetry Streaming**
- Connect ERA5 / NOAA GFS / IGRA atmospheric wind & density profiles (with caching and provenance).
- Add WebSocket telemetry streaming (`/ws/telemetry/{simulation_id}`) and Parquet/HDF5 historical storage.

### Why It Has Priority
Per the dependency-aware roadmap, the **6-DOF Physics Engine** is the authoritative scientific foundation of VYOMASTRA. Telemetry streaming (Phase 5), 3D trajectory visualisation (Phase 6), AI trajectory prediction (Phase 7), and trajectory optimisation (Phase 9) all depend on real physics-generated flight states.

## 3. Required Dependencies
- `numpy` and `scipy` in `backend/.venv` (CPU-compatible, standard scientific stack).

## 4. Expected Deliverables
1. **Physics Engine (`backend/services/physics_engine/`)**:
   - `frames.py`: ECI, ECEF, Local ENU, Body frame transformations, WGS84 geodetic ↔ ECEF, quaternion kinematics & rotation matrices.
   - `atmosphere.py`: US Standard Atmosphere 1976 (0–86 km) + exponential thermosphere extension (>86 km).
   - `gravity.py`: Central inverse-square gravity + J2 oblateness perturbation.
   - `propulsion.py`: Stage-based thrust, mass flow, propellant depletion, and time-varying inertia tensor.
   - `aerodynamics.py`: Relative wind velocity, dynamic pressure, axial/normal forces, restoring & damping moments.
   - `solver.py`: Rigid-body 6-DOF state $X = [r, v, q, \omega]^T$ integrated with `scipy.integrate.solve_ivp` (`RK45` / `DOP853`).
2. **Educational 6-DOF Reference Vehicle (`VYM-EDU-1`)**: Complete, non-proprietary 2-stage educational rocket in `vehicle_service` so users can immediately run validated 6-DOF simulations.
3. **Simulation API (`POST /api/v1/simulations/run`)**: Validates mission + vehicle completeness, executes the 6-DOF solver, and returns full trajectory time-series & summary metrics.
4. **Frontend Integration**: Enable `RUN 6-DOF` in `SimulationPage.tsx` and `OverviewPage.tsx`, display real physics telemetry charts/metrics, and plot the actual simulated 3D trajectory polyline on the CesiumJS Earth.
5. **Scientific Validation Suite (`backend/tests/test_physics_6dof.py`)**: Frame round-trips, quaternion unit-norm, analytical free-fall & Tsiolkovsky checks, RK45 vs DOP853 convergence, and API integration tests.

## 5. Acceptance Criteria
- All analytical and numerical physics validation tests pass in `pytest`.
- `POST /api/v1/simulations/run` executes a reproducible 6-DOF flight for `VYM-EDU-1` and rejects incomplete presets with a clear HTTP 422 explanation.
- Frontend builds cleanly (`tsc -b && vite build`) and renders the real backend trajectory on CesiumJS.
