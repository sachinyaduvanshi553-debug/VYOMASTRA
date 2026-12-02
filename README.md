# VYOMASTRA
### AI-Powered 6-DOF Rocket Trajectory Simulation & Intelligence Platform

> **From Earth's Gravity to the Infinite Beyond.**

VYOMASTRA is a research-grade aerospace simulation and AI intelligence platform combining rigid-body 6-DOF flight dynamics, atmospheric/environmental modelling, telemetry streaming, AI trajectory prediction (LSTM, GRU, Transformer, PINN), anomaly detection, orbital mechanics, trajectory optimisation, satellite computer vision, and 3D CesiumJS Earth visualisation.

---

## Current Project State (Phase 1 & 2 Foundation)

- **Backend**: FastAPI REST API v1 (`backend/app/main.py`) with SQLAlchemy persistence (SQLite default for local workstation startup; PostgreSQL + PostGIS ready via `DATABASE_URL` and `docker-compose.yml`).
- **Mission & Vehicle Services**: Full Mission CRUD (`/api/v1/missions`) and documented Educational Vehicle Preset Registry (`/api/v1/vehicles`) that explicitly marks proprietary parameters as unavailable rather than inventing data.
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + CesiumJS Mission Control interface with 12 workspace screens and honest uninitialized/idle indicators.
- **Physics, AI, Orbital, Weather & Vision Engines**: Scheduled for Phases 3–11 (currently reported as `NOT INITIALISED` / `NOT TRAINED` / `NOT CONNECTED`).

---

## Quick Start

### 1. Backend (FastAPI)
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
API Docs: http://127.0.0.1:8000/docs

### 2. Frontend (React + Vite + CesiumJS)
```powershell
cd frontend
npm run dev
```
UI: http://localhost:5173

See [INSTALLATION_GUIDE.md](./INSTALLATION_GUIDE.md) and [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md) for full details.
