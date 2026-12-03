"""Real-World Rocket Data Acquisition & Provenance API endpoints (Phase 8)."""
from typing import Any, Dict, List
from fastapi import APIRouter
from services.real_data import get_real_data_service

router = APIRouter(prefix="/real-data", tags=["Real Data"])


@router.get("/sources", summary="List real-world rocket data sources and licenses")
def list_real_sources() -> List[Dict[str, Any]]:
    return get_real_data_service().list_sources()


@router.get("/manifests", summary="List preserved raw dataset manifests with SHA-256 checksums")
def list_manifests():
    return get_real_data_service().list_manifests()


@router.get("/zenodo/flights", summary="List parsed flights from acquired Zenodo Rocket Flight Database")
def list_zenodo_flights():
    return get_real_data_service().get_zenodo_flights()
