# VYOMASTRA — Baseline Test Report

**Execution Date:** 2026-12-03
**Environment:** Windows, Python `3.11.0` (`backend/.venv`), Node.js `v24.11.1`, npm `11.6.2`

---

## 1. Successfully Executed Tests

| Suite | Command | Result | Details |
| :--- | :--- | :--- | :--- |
| Backend Smoke Tests | `.\backend\.venv\Scripts\python.exe -m pytest backend\tests\test_smoke.py -v` | **PASSED (4/4)** | `test_health_endpoint`, `test_system_status_honest_defaults`, `test_vehicle_presets_seeded`, `test_mission_crud_lifecycle` (2.35s) |
| Frontend Unit Tests | `cd frontend; npm run test` | **PASSED (1/1)** | `src/App.test.tsx` (2.30s) |
| Frontend Typecheck & Build | `cd frontend; npm run build` | **PASSED** | `tsc -b && vite build` succeeded with 0 errors (verified at baseline commit `4d274b4`) |

## 2. Failed Tests
- None.

## 3. Tests That Could Not Be Executed
- **6-DOF Physics Validation**: Not executed (physics engine not yet implemented).
- **AI / Anomaly / Weather / Vision Evaluations**: Not executed (models not implemented/trained).
- **PostgreSQL + PostGIS Integration**: Not executed (`docker` and `psql` unavailable locally; SQLite verified instead).

## 4. Features Not Verified in Browser E2E
- Live Playwright end-to-end browser click-through (scheduled for Phase 12).
