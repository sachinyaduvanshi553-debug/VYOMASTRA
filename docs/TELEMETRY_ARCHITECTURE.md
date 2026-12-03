# VYOMASTRA — Telemetry Architecture

## Pipeline
1. **Physics Output (`SimulationResult`)**: Authoritative ECI/ECEF/Body states, forces, and atmospheric states.
2. **Telemetry Builder (`telemetry_builder.py`)**: Maps samples to strongly typed `TelemetryRecord`s with sequential `sequence_number` and `wall_time_utc`.
3. **Validator (`telemetry_validator.py`)**: Verifies monotonic sequence numbers, monotonic simulation time, and positive mass.
4. **Parquet Storage (`storage_manager.py`)**: Persists `part-000.parquet` + `metadata.json` under `data/telemetry/simulation_id=<id>/`.
5. **WebSocket Publisher (`telemetry_publisher.py`)**: Publishes lifecycle and update frames into bounded subscriber queues.
