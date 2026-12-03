"""Dataset Generation & Registry API endpoints (Phase 7)."""
from pathlib import Path
from typing import Any, Dict, List
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, status
from fastapi.responses import FileResponse

from services.dataset_generation import get_dataset_service
from services.dataset_generation.schemas import DatasetGenerationConfig, DatasetMetadata
from services.dataset_generation.storage import DatasetNotFoundError

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post("/generate", response_model=DatasetMetadata, status_code=status.HTTP_202_ACCEPTED, summary="Queue synthetic 6-DOF dataset generation job")
def generate_dataset(payload: DatasetGenerationConfig, background_tasks: BackgroundTasks) -> DatasetMetadata:
    if "VYM-EDU-1" not in payload.vehicle_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only complete educational models (VYM-EDU-1) are supported for synthetic dataset generation.",
        )
    svc = get_dataset_service()
    meta = svc.create_job(payload)
    background_tasks.add_task(svc.execute_job, meta.dataset_id, payload)
    return meta


@router.get("", response_model=List[DatasetMetadata], summary="List generated trajectory datasets")
def list_datasets() -> List[DatasetMetadata]:
    return get_dataset_service().list_datasets()


@router.get("/{dataset_id}", response_model=DatasetMetadata, summary="Get dataset job status and metadata")
def get_dataset(dataset_id: str) -> DatasetMetadata:
    try:
        return get_dataset_service().get_metadata(dataset_id)
    except DatasetNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found.")


@router.get("/{dataset_id}/metadata", response_model=DatasetMetadata, summary="Get dataset metadata")
def get_dataset_metadata(dataset_id: str) -> DatasetMetadata:
    try:
        return get_dataset_service().get_metadata(dataset_id)
    except DatasetNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset metadata not found.")


@router.get("/{dataset_id}/quality", summary="Get dataset numerical quality and distribution report")
def get_dataset_quality(dataset_id: str) -> Dict[str, Any]:
    try:
        return get_dataset_service().get_quality(dataset_id)
    except DatasetNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset quality report not found.")


@router.get("/{dataset_id}/splits", summary="Get dataset scenario-independent split manifest")
def get_dataset_splits(dataset_id: str) -> Dict[str, Any]:
    try:
        return get_dataset_service().get_splits(dataset_id)
    except DatasetNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset split manifest not found.")


@router.get("/{dataset_id}/download", summary="Download Parquet dataset split")
def download_dataset_parquet(
    dataset_id: str,
    split: str = Query(default="train", pattern="^(train|validation|test)$"),
) -> FileResponse:
    svc = get_dataset_service()
    path = Path(svc.base_dir) / dataset_id / split / "part-000.parquet"
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset Parquet split not found.")
    return FileResponse(
        path=str(path),
        media_type="application/octet-stream",
        filename=f"{dataset_id}_{split}.parquet",
    )
