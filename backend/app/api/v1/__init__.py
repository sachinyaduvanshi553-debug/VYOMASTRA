"""API v1 router aggregation."""
from fastapi import APIRouter
from .health import router as health_router
from .missions import router as missions_router
from .vehicles import router as vehicles_router
from .system import router as system_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(missions_router)
api_v1_router.include_router(vehicles_router)
api_v1_router.include_router(system_router)
