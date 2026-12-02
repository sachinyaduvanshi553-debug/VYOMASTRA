"""Health check endpoint."""
from datetime import datetime, timezone
from fastapi import APIRouter
from app.config import get_settings
from app.database.session import check_db_health
from app.schemas.system import HealthResponse, DatabaseHealth

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="API and database health check")
def health_check() -> HealthResponse:
    settings = get_settings()
    db_status = check_db_health()
    overall = "ok" if db_status["status"] == "connected" else "degraded"
    return HealthResponse(
        status=overall,
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
        database=DatabaseHealth(**db_status),
    )
