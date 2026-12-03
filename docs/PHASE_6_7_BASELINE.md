# VYOMASTRA — Phase 6 & Phase 7 Baseline Report

**Audit Date:** 2026-12-03
**Baseline State:** Phases 0–5 completed and verified (28/28 backend tests passing, 1/1 frontend Vitest passing).

---

## 1. Existing 3D Visualisation Baseline (`frontend/src/components/EarthViewport.tsx`)
- CesiumJS `Viewer` already initialized with OpenStreetMap fallback (when `VITE_CESIUM_ION_TOKEN` is unset), globe lighting, sky atmosphere, and launch-site point marker.
- Renders simulated trajectory polyline (`Cesium.Cartesian3.fromDegreesArrayHeights`), apogee point marker, and a single `PLAYBACK T+` range slider moving an orange point marker across discrete samples.
- **Gaps for Phase 6**:
  1. No 3D glTF/GLB rocket model (`frontend/public/models/rocket/` is empty).
  2. Rocket marker has no attitude orientation (`q_body_to_eci` is not converted to ECEF/Cesium quaternion) and no SLERP/position interpolation.
  3. No Play/Pause/Resume/Restart or playback speed controls (`0.25x`–`10x`).
  4. Camera presets snap once on state change rather than smoothly tracking in Rocket Chase / Side views.
  5. No clickable timeline event markers, mission telemetry overlay, or engine-state-linked plume.

## 2. Existing Dataset & Simulation Baseline (`backend/services/`)
- `physics_engine/` (`run_simulation`) generates reproducible 13-state 6-DOF trajectories with ECI position/velocity/acceleration, scalar-first quaternion, angular velocity, mass, propellant, forces, and atmospheric states.
- `telemetry/` (`PyArrow`) persists simulation records to Parquet (`data/telemetry/`).
- **Gaps for Phase 7**:
  1. No `backend/services/dataset_generation/` package exists.
  2. No multi-scenario generator, feature engineering, multi-horizon windowing, simulation-independent train/val/test splitter, leakage validator, or `/api/v1/datasets/*` API.
  3. `DataCenterPage.tsx` currently displays only static dataset registry cards.
