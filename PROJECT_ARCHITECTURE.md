# VYOMASTRA — System Architecture

## Architectural Principles

1. **Modular Service-Oriented Monolith**: Clean service boundaries inside `backend/services/` so scientific modules can be extracted later without premature distributed complexity.
2. **Physics as Authoritative Source**: All simulated flight states originate from the 6-DOF physics engine (Phase 3). AI models enhance prediction and anomaly detection; they never replace physics.
3. **Strict Data Category Separation**: Real observations, historical datasets, physics-simulated values, AI predictions, synthetic training data, and demonstration data are never mixed without explicit labelling.
4. **Frontend / Backend Separation**: No scientific calculations are performed in React components.

## Implemented Components (Current)

```
USER
 |
 v
REACT + CESIUMJS FRONTEND (frontend/)
 |  REST API (/api/v1/*)
 v
API GATEWAY — FASTAPI (backend/app/main.py)
 |
 +--> Mission Service (backend/services/mission_service/)
 +--> Vehicle Service (backend/services/vehicle_service/)
 +--> System Status & Health (/api/v1/health, /api/v1/system/status)
 |
 v
SQLALCHEMY ORM (SQLite local default / PostgreSQL + PostGIS target)
```

## Planned Components (Phases 3–12)

- **Phase 3**: 6-DOF Physics Engine, Propulsion, Aerodynamics
- **Phase 4**: Environment & Atmospheric Engine (ERA5, NOAA GFS/IGRA, IMD, MOSDAC)
- **Phase 5**: Telemetry Engine + WebSocket + Parquet/HDF5 storage + Redis pub/sub
- **Phase 7–8**: AI Trajectory Prediction (LSTM/GRU/Transformer/PINN) & Anomaly Detection
- **Phase 9**: Orbital Mechanics & Trajectory Optimisation (PSO/GA/DE/SQP)
- **Phase 10–11**: Weather AI, Satellite Computer Vision, XAI & Scientific Reporting
