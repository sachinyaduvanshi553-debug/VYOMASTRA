"""VYOMASTRA FastAPI Application Entrypoint."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db, SessionLocal
from app.api.v1 import api_v1_router
from app.api.ws_telemetry import router as ws_telemetry_router
from services.vehicle_service.service import seed_documented_presets

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables and documented vehicle presets on startup."""
    init_db()
    db = SessionLocal()
    try:
        seed_documented_presets(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "VYOMASTRA — AI-Powered 6-DOF Rocket Trajectory Simulation & Intelligence Platform. "
        "Scientific API Gateway."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
app.include_router(ws_telemetry_router)


@app.get("/", tags=["Root"])
def root() -> dict:
    return {
        "platform": settings.app_name,
        "tagline": "From Earth's Gravity to the Infinite Beyond.",
        "version": settings.app_version,
        "docs_url": "/docs",
        "health_url": f"{settings.api_v1_prefix}/health",
    }
