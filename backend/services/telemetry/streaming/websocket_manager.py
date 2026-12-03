"""Bounded-queue WebSocket connection manager for telemetry streaming."""
import asyncio
from collections import defaultdict
from typing import Dict, Set
from fastapi import WebSocket


class TelemetryWebSocketManager:
    """Manages active WebSocket clients per simulation_id with bounded backpressure queues."""

    def __init__(self, queue_capacity: int = 256) -> None:
        self.queue_capacity = max(8, queue_capacity)
        self._subscribers: Dict[str, Set[asyncio.Queue]] = defaultdict(set)

    def subscribe(self, simulation_id: str) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=self.queue_capacity)
        self._subscribers[simulation_id].add(q)
        return q

    def unsubscribe(self, simulation_id: str, queue: asyncio.Queue) -> None:
        if simulation_id in self._subscribers:
            self._subscribers[simulation_id].discard(queue)
            if not self._subscribers[simulation_id]:
                del self._subscribers[simulation_id]

    def publish_nowait(self, simulation_id: str, frame: dict) -> int:
        """Non-blocking publish to all subscriber queues; drops oldest frame on slow client."""
        queues = list(self._subscribers.get(simulation_id, ()))
        delivered = 0
        for q in queues:
            if q.full():
                try:
                    q.get_nowait()  # Drop oldest to bound memory on slow consumer
                except asyncio.QueueEmpty:
                    pass
            try:
                q.put_nowait(frame)
                delivered += 1
            except asyncio.QueueFull:
                pass
        return delivered

    async def stream_queue_to_websocket(self, websocket: WebSocket, queue: asyncio.Queue) -> None:
        """Pump queued frames to WebSocket until client disconnects or terminal frame arrives."""
        while True:
            frame = await queue.get()
            await websocket.send_json(frame)
            if frame.get("event_type") in ("SIMULATION_COMPLETED", "SIMULATION_FAILED"):
                break
