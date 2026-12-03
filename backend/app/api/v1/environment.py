"""Atmospheric environment API endpoints."""
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from services.atmospheric_data import get_atmospheric_service
from services.atmospheric_data.processing import build_validated_profile
from services.atmospheric_data.providers import ProviderConfigurationError, ProviderFetchError
from services.atmospheric_data.schemas import (
    AtmosphericLevel,
    AtmosphericMetadata,
    AtmosphericProfile,
    AtmosphericProviderInfo,
)

router = APIRouter(prefix="/environment", tags=["Environment"])


class ProfileBuildRequest(BaseModel):
    provider_id: str = "us76"
    latitude_deg: float = Field(default=13.7199, ge=-90.0, le=90.0)
    longitude_deg: float = Field(default=80.2304, ge=-180.0, le=180.0)
    timestamp_utc: Optional[str] = None
    levels: Optional[List[AtmosphericLevel]] = None


class ProviderRetrieveRequest(BaseModel):
    latitude_deg: float = Field(default=13.7199, ge=-90.0, le=90.0)
    longitude_deg: float = Field(default=80.2304, ge=-180.0, le=180.0)
    timestamp_utc: str = Field(default="2026-12-01T00:00:00Z")
    lead_hour: int = Field(default=0, ge=0, le=384)
    station_id: Optional[str] = None


@router.get("/providers", response_model=List[AtmosphericProviderInfo], summary="List atmospheric providers and connection status")
def list_providers() -> List[AtmosphericProviderInfo]:
    return get_atmospheric_service().list_providers()


@router.post("/profile", response_model=AtmosphericProfile, status_code=status.HTTP_201_CREATED, summary="Build or upload a validated atmospheric profile")
def create_or_build_profile(payload: ProfileBuildRequest) -> AtmosphericProfile:
    svc = get_atmospheric_service()
    ts = payload.timestamp_utc or datetime.now(timezone.utc).isoformat()
    if payload.levels:
        meta = AtmosphericMetadata(
            data_type="USER_UPLOADED",
            provider="User Uploaded Profile",
            dataset_identifier="user-custom-profile",
            data_source="User Provided Atmospheric Profile (DATA TYPE: USER_UPLOADED)",
            timestamp_utc=ts,
            retrieval_timestamp_utc=datetime.now(timezone.utc).isoformat(),
            latitude_deg=payload.latitude_deg,
            longitude_deg=payload.longitude_deg,
        )
        profile = build_validated_profile(payload.levels, meta)
        svc.store_profile(profile)
        return profile
    return svc.build_standard_profile(payload.latitude_deg, payload.longitude_deg, ts)


@router.post("/era5/retrieve", response_model=AtmosphericProfile, summary="Retrieve ERA5 historical reanalysis subset")
def retrieve_era5(payload: ProviderRetrieveRequest) -> AtmosphericProfile:
    svc = get_atmospheric_service()
    try:
        return svc.retrieve_from_provider(
            "era5", payload.latitude_deg, payload.longitude_deg, payload.timestamp_utc
        )
    except ProviderConfigurationError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except ProviderFetchError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.post("/gfs/retrieve", response_model=AtmosphericProfile, summary="Retrieve NOAA GFS forecast subset")
def retrieve_gfs(payload: ProviderRetrieveRequest) -> AtmosphericProfile:
    svc = get_atmospheric_service()
    try:
        return svc.retrieve_from_provider(
            "noaa_gfs",
            payload.latitude_deg,
            payload.longitude_deg,
            payload.timestamp_utc,
            lead_hour=payload.lead_hour,
        )
    except ProviderFetchError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.post("/igra/retrieve", response_model=AtmosphericProfile, summary="Retrieve NOAA IGRA radiosonde profile")
def retrieve_igra(payload: ProviderRetrieveRequest) -> AtmosphericProfile:
    svc = get_atmospheric_service()
    try:
        return svc.retrieve_from_provider(
            "igra",
            payload.latitude_deg,
            payload.longitude_deg,
            payload.timestamp_utc,
            station_id=payload.station_id,
        )
    except ProviderFetchError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.get("/profiles/{profile_id}", response_model=AtmosphericProfile, summary="Retrieve stored atmospheric profile by ID")
def get_profile(profile_id: str) -> AtmosphericProfile:
    prof = get_atmospheric_service().get_profile(profile_id)
    if not prof:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atmospheric profile not found.")
    return prof
