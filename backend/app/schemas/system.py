"""System health and subsystem status schemas."""
from typing import Dict, List, Optional
from pydantic import BaseModel


class DatabaseHealth(BaseModel):
    status: str
    backend: str
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    environment: str
    timestamp_utc: str
    database: DatabaseHealth


class SubsystemInfo(BaseModel):
    name: str
    status: str
    message: str


class ExternalProviderStatus(BaseModel):
    provider: str
    status: str
    configured: bool
    category: str


class SubsystemStatusResponse(BaseModel):
    subsystems: List[SubsystemInfo]
    external_providers: List[ExternalProviderStatus]
    simulation_engine_status: str
    ai_model_status: str
    data_sources_summary: Dict[str, str]
