"""API v1 router aggregation."""
from fastapi import APIRouter
from .health import router as health_router
from .missions import router as missions_router
from .vehicles import router as vehicles_router
from .system import router as system_router
from .simulations import router as simulations_router
from .environment import router as environment_router
from .telemetry import router as telemetry_router
from .datasets import router as datasets_router
from .ai import router as ai_router
from .real_data import router as real_data_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(missions_router)
api_v1_router.include_router(vehicles_router)
api_v1_router.include_router(system_router)
api_v1_router.include_router(simulations_router)
api_v1_router.include_router(environment_router)
api_v1_router.include_router(telemetry_router)
api_v1_router.include_router(datasets_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(real_data_router)

from .forecast import router as forecast_router
api_v1_router.include_router(forecast_router)

