"""FastAPI WebSocket telemetry streaming endpoint (/ws/telemetry/{simulation_id})."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.telemetry import get_telemetry_service
from services.telemetry.storage import TelemetryNotFoundError
from services.telemetry.streaming import make_stream_frame

router = APIRouter()


@router.websocket("/ws/telemetry/{simulation_id}")
async def websocket_telemetry_stream(websocket: WebSocket, simulation_id: str) -> None:
    """Stream actual simulation telemetry or explicit historical replay from Parquet."""
    await websocket.accept()
    svc = get_telemetry_service()

    # Check if simulation exists in persisted Parquet storage
    try:
        meta, records = svc.storage.load(simulation_id)
    except TelemetryNotFoundError:
        meta, records = None, []

    if meta is not None:
        # Completed simulation exists on disk: explicit HISTORICAL_REPLAY policy
        await websocket.send_json(
            make_stream_frame(
                simulation_id=simulation_id,
                simulation_time=0.0,
                sequence_number=0,
                event_type="HISTORICAL_REPLAY",
                stream_mode="HISTORICAL_REPLAY",
                payload={
                    "notice": "Live stream ended; replaying persisted Parquet telemetry.",
                    "status": meta.status,
                    "record_count": len(records),
                },
            )
        )
        try:
            for rec in records:
                await websocket.send_json(
                    make_stream_frame(
                        simulation_id=simulation_id,
                        simulation_time=rec.simulation_time_s,
                        sequence_number=rec.sequence_number,
                        event_type="TELEMETRY_UPDATE",
                        stream_mode="HISTORICAL_REPLAY",
                        payload=rec.model_dump(),
                    )
                )
            await websocket.send_json(
                make_stream_frame(
                    simulation_id=simulation_id,
                    simulation_time=records[-1].simulation_time_s if records else 0.0,
                    sequence_number=len(records),
                    event_type="SIMULATION_COMPLETED",
                    stream_mode="HISTORICAL_REPLAY",
                    payload={"summary": meta.summary, "status": meta.status},
                )
            )
        except WebSocketDisconnect:
            return
        await websocket.close(code=1000)
        return

    # If no persisted record exists, check if it's an invalid/unknown simulation ID
    # Wait for active live subscription only if registered, otherwise return 4404 error frame
    if simulation_id not in svc.ws_manager._subscribers and not simulation_id.startswith("live-"):
        await websocket.send_json(
            make_stream_frame(
                simulation_id=simulation_id,
                simulation_time=0.0,
                sequence_number=0,
                event_type="ERROR",
                payload={"detail": f"Unknown simulation_id '{simulation_id}'."},
            )
        )
        await websocket.close(code=4404)
        return

    queue = svc.ws_manager.subscribe(simulation_id)
    try:
        await svc.ws_manager.stream_queue_to_websocket(websocket, queue)
    except WebSocketDisconnect:
        pass
    finally:
        svc.ws_manager.unsubscribe(simulation_id, queue)
