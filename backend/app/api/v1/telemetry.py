"""Persisted Parquet telemetry REST API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from services.telemetry import get_telemetry_service
from services.telemetry.schemas import TelemetryMetadata, TelemetryRecord
from services.telemetry.storage import TelemetryCorruptError, TelemetryNotFoundError

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


class TelemetryListResponse(BaseModel):
    simulation_id: str
    data_category: str
    total_records: int
    offset: int
    records: List[TelemetryRecord]


@router.get("/{simulation_id}", response_model=TelemetryListResponse, summary="Read persisted Parquet telemetry records")
def get_telemetry_records(
    simulation_id: str,
    offset: int = Query(default=0, ge=0),
    limit: Optional[int] = Query(default=500, ge=1, le=5000),
) -> TelemetryListResponse:
    svc = get_telemetry_service()
    try:
        meta, records = svc.storage.load(simulation_id, offset=offset, limit=limit)
    except TelemetryNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Telemetry not found for simulation_id.")
    except TelemetryCorruptError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))

    return TelemetryListResponse(
        simulation_id=simulation_id,
        data_category=meta.data_category,
        total_records=meta.record_count,
        offset=offset,
        records=records,
    )


@router.get("/{simulation_id}/metadata", response_model=TelemetryMetadata, summary="Get telemetry metadata manifest")
def get_telemetry_metadata(simulation_id: str) -> TelemetryMetadata:
    svc = get_telemetry_service()
    try:
        return svc.storage.load_metadata(simulation_id)
    except TelemetryNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Telemetry metadata not found.")
    except TelemetryCorruptError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))


@router.get("/{simulation_id}/download", summary="Download raw Parquet telemetry file")
def download_telemetry_parquet(simulation_id: str) -> FileResponse:
    svc = get_telemetry_service()
    try:
        path = svc.storage.get_parquet_path(simulation_id)
    except TelemetryNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parquet telemetry file not found.")
    return FileResponse(
        path=str(path),
        media_type="application/octet-stream",
        filename=f"vyomastra_{simulation_id}.parquet",
    )
