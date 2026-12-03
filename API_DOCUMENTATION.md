# VYOMASTRA — API Documentation

Interactive OpenAPI / Swagger UI is available at `http://127.0.0.1:8000/docs` when the backend is running.

## Implemented Endpoints (v1)

### Health & System
- `GET /api/v1/health` — Returns API status, version, timestamp, and database connectivity.
- `GET /api/v1/system/status` — Returns honest readiness of all subsystems and external API providers (`NOT_INITIALISED`, `NOT_TRAINED`, `NOT_CONNECTED`).

### Missions
- `GET /api/v1/missions` — List all saved mission configurations.
- `POST /api/v1/missions` — Create a new reproducible mission configuration.
- `GET /api/v1/missions/{mission_id}` — Retrieve mission by UUID.
- `PUT /api/v1/missions/{mission_id}` — Update mission configuration.
- `DELETE /api/v1/missions/{mission_id}` — Delete mission configuration.

### Vehicles
- `GET /api/v1/vehicles` — List documented educational vehicle presets, `VYM-EDU-1`, and custom vehicles.
- `POST /api/v1/vehicles` — Create a custom educational vehicle.
- `GET /api/v1/vehicles/{vehicle_id}` — Retrieve vehicle details including `unavailable_parameters` and `data_source`.

### Simulations (6-DOF)
- `POST /api/v1/simulations` — Create, execute, persist to Parquet, and publish to WebSocket subscribers.
- `GET /api/v1/simulations/{simulation_id}` — Retrieve simulation metadata (from cache or Parquet on disk).
- `GET /api/v1/simulations/{simulation_id}/results` — Retrieve full physics & atmospheric telemetry time-series (survives restarts).
- `POST /api/v1/simulations/{simulation_id}/validate` — Run numerical consistency checks.
- `POST /api/v1/simulations/run` — Synchronous 6-DOF trajectory simulation shortcut.

### Atmospheric Environment
- `GET /api/v1/environment/providers` — List atmospheric providers (`us76`, `era5`, `noaa_gfs`, `igra`, `user_uploaded`) and connection status.
- `POST /api/v1/environment/profile` — Build US76 or validate an uploaded SI atmospheric profile.
- `POST /api/v1/environment/era5/retrieve` — Retrieve ERA5 historical reanalysis subset (requires `COPERNICUS_CDS_API_KEY`).
- `POST /api/v1/environment/gfs/retrieve` — Retrieve NOAA GFS forecast subset.
- `POST /api/v1/environment/igra/retrieve` — Retrieve NOAA IGRA v2 radiosonde sounding.
- `GET /api/v1/environment/profiles/{profile_id}` — Fetch stored atmospheric profile.

### Telemetry & Streaming
- `GET /api/v1/telemetry/{simulation_id}` — Read persisted Parquet telemetry records (`offset`, `limit`).
- `GET /api/v1/telemetry/{simulation_id}/metadata` — Read Parquet `metadata.json` manifest.
- `GET /api/v1/telemetry/{simulation_id}/download` — Download `part-000.parquet`.
- `WS /ws/telemetry/{simulation_id}` — WebSocket stream (`LIVE` updates or explicit `HISTORICAL_REPLAY` from Parquet).
