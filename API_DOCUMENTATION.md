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
- `GET /api/v1/vehicles` — List documented educational vehicle presets and custom vehicles.
- `POST /api/v1/vehicles` — Create a custom educational vehicle.
- `GET /api/v1/vehicles/{vehicle_id}` — Retrieve vehicle details including `unavailable_parameters` and `data_source`.
