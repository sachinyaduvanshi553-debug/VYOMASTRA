# VYOMASTRA — Phase 5 Architecture

## New Service Modules (`backend/services/`)
- `atmospheric_data/`:
  - `providers/`: `ERA5Provider`, `NOAAGFSProvider`, `IGRAProvider`, `BaseAtmosphericProvider`
  - `schemas/`: `AtmosphericLevel`, `AtmosphericProfile`, `AtmosphericMetadata`, `AtmosphericProviderInfo`
  - `processing/`: `unit_conversion.py`, `data_validation.py`, `vertical_interpolation.py`, `temporal_interpolation.py`, `spatial_interpolation.py`, `profile_builder.py`
  - `cache/`: `AtmosphericCacheManager` (file-backed TTL cache in `data/external/cache/`)
  - `service.py`: `AtmosphericDataService`
- `telemetry/`:
  - `schemas/`: `TelemetryRecord`, `TelemetryMetadata`
  - `processing/`: `telemetry_builder.py`, `telemetry_validator.py`
  - `storage/`: `parquet_writer.py`, `parquet_reader.py`, `storage_manager.py` (PyArrow Parquet under `data/telemetry/simulation_id=<id>/`)
  - `streaming/`: `stream_protocol.py`, `websocket_manager.py` (bounded queues), `telemetry_publisher.py`
  - `service.py`: `TelemetryService`

## Coupling with Phase 4 Physics Engine
`physics_engine/environment/environment_state.py` accepts an optional validated `AtmosphericProfile`, interpolates thermodynamic & wind state at $(h, \text{lat}, \text{lon}, t_s)$, transforms local ENU wind into ECI, and passes it into `compute_aerodynamic_forces_moments` without double-counting Earth rotation.
