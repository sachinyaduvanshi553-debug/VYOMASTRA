# VYOMASTRA
### AI-Powered 6-DOF Rocket Trajectory Simulation & Intelligence Platform

> **From Earth's Gravity to the Infinite Beyond.**

VYOMASTRA is a research-grade aerospace simulation and AI intelligence platform combining rigid-body 6-DOF flight dynamics, atmospheric/environmental modelling, telemetry streaming, AI trajectory prediction (LSTM, GRU, Transformer, PINN), anomaly detection, orbital mechanics, trajectory optimisation, satellite computer vision, and 3D CesiumJS Earth visualisation.

---

## Current Project State (Phases 0–3 Completed)

- **Backend**: FastAPI REST API v1 (`backend/app/main.py`) with SQLAlchemy persistence (SQLite default; PostgreSQL + PostGIS ready via `DATABASE_URL` and `docker-compose.yml`).
- **6-DOF Physics Engine**: Rigid-body quaternion solver (`backend/services/physics_engine/`) with ECI/ECEF/ENU/Body frames, US Standard Atmosphere 1976, J2 gravity, stage propulsion, and `RK45`/`DOP853` integration (`POST /api/v1/simulations/run`).
- **Mission & Vehicle Services**: Mission CRUD (`/api/v1/missions`) and Vehicle Registry (`/api/v1/vehicles`) with 4 partial real-world presets + `VYM-EDU-1 (Educational 6-DOF Reference)`.
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + CesiumJS Mission Control interface with live 6-DOF simulation execution and 3D trajectory polyline rendering.
- **AI, Orbital, Weather & Vision Engines**: Scheduled for Phases 4–11 (reported honestly as `NOT TRAINED` / `NOT CONNECTED` / `NOT INITIALISED`).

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
