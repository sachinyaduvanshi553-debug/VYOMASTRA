# VYOMASTRA — WebSocket Telemetry Stream Protocol

**Endpoint:** `WS /ws/telemetry/{simulation_id}`

## Frame Structure
```json
{
  "simulation_id": "<uuid>",
  "simulation_time": 12.0,
  "wall_time": "2026-12-03T14:50:00+00:00",
  "sequence_number": 6,
  "event_type": "TELEMETRY_UPDATE",
  "stream_mode": "LIVE | HISTORICAL_REPLAY",
  "payload": {}
}
```

## Lifecycle Events
- `SIMULATION_STARTED`
- `TELEMETRY_UPDATE`
- `PHASE_TRANSITION`
- `SIMULATION_WARNING`
- `SIMULATION_COMPLETED`
- `SIMULATION_FAILED`
- `HISTORICAL_REPLAY` (emitted explicitly when connecting to an already-completed simulation persisted in Parquet)
- `ERROR` (emitted before closing with code `4404` when `simulation_id` does not exist)

## Backpressure Policy
Each subscriber queue is bounded (`WS_QUEUE_CAPACITY`, default `256`). If a slow consumer fills its queue, the oldest frame is dropped so memory stays bounded.
