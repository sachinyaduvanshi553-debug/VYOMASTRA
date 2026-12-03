# VYOMASTRA — Telemetry Parquet Storage

## Directory Layout
```
data/telemetry/
└── simulation_id=<uuid>/
    ├── part-000.parquet   # PyArrow Parquet (Snappy compression, microsecond timestamps)
    └── metadata.json      # TelemetryMetadata manifest (summary, events, warnings, units)
```

## Persistence Guarantee
- Completed simulations survive backend restarts and are automatically reloaded by `GET /api/v1/simulations/{id}`, `GET /api/v1/simulations/{id}/results`, `GET /api/v1/telemetry/{id}`, `GET /api/v1/telemetry/{id}/metadata`, and `GET /api/v1/telemetry/{id}/download`.
- Large numerical time-series are never stored in SQLite JSON columns.
