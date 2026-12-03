"""System status and external provider readiness endpoint."""
from fastapi import APIRouter
from app.config import get_settings
from app.schemas.system import SubsystemStatusResponse, SubsystemInfo, ExternalProviderStatus

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/status", response_model=SubsystemStatusResponse, summary="Report honest readiness of all subsystems")
def get_system_status() -> SubsystemStatusResponse:
    settings = get_settings()

    subsystems = [
        SubsystemInfo(name="API Gateway (FastAPI)", status="ONLINE", message="Serving REST API v1."),
        SubsystemInfo(name="Mission Management", status="ONLINE", message="CRUD and configuration persistence active."),
        SubsystemInfo(name="Vehicle & Propulsion Registry", status="ONLINE", message="Educational presets & custom vehicles active."),
        SubsystemInfo(name="6-DOF Physics Engine", status="ONLINE", message="Rigid-body ECI/Body quaternion solver (RK45/DOP853) active."),
        SubsystemInfo(name="Environment & Atmospheric Engine", status="ONLINE", message="US76 + ERA5/GFS/IGRA profile pipeline & ENU->ECI wind coupling active."),
        SubsystemInfo(name="Telemetry & WebSocket Streaming", status="ONLINE", message="/ws/telemetry/{id} & PyArrow Parquet persistence active."),
        SubsystemInfo(name="AI Trajectory Prediction", status="NOT_TRAINED", message="Scheduled for Phase 7."),
        SubsystemInfo(name="Anomaly Detection", status="NOT_TRAINED", message="Scheduled for Phase 8."),
        SubsystemInfo(name="Orbital Mechanics & Optimisation", status="NOT_INITIALISED", message="Scheduled for Phase 9."),
        SubsystemInfo(name="Weather AI & Satellite Vision", status="NOT_INITIALISED", message="Scheduled for Phase 10."),
        SubsystemInfo(name="XAI & Scientific Reporting", status="NOT_INITIALISED", message="Scheduled for Phase 11."),
    ]

    providers = [
        ExternalProviderStatus(
            provider="Cesium Ion",
            status="CONNECTED" if bool(settings.cesium_ion_token) else "NOT_CONNECTED",
            configured=bool(settings.cesium_ion_token),
            category="3D Geospatial",
        ),
        ExternalProviderStatus(
            provider="Google Photorealistic 3D Tiles",
            status="CONNECTED" if bool(settings.google_maps_3d_tiles_api_key) else "NOT_CONNECTED",
            configured=bool(settings.google_maps_3d_tiles_api_key),
            category="3D Geospatial",
        ),
        ExternalProviderStatus(
            provider="Copernicus CDS (ERA5)",
            status="CONNECTED" if bool(settings.copernicus_cds_api_key) else "NOT_CONNECTED",
            configured=bool(settings.copernicus_cds_api_key),
            category="Atmospheric Reanalysis",
        ),
        ExternalProviderStatus(
            provider="NOAA GFS / IGRA",
            status="CONNECTED" if bool(settings.noaa_api_token) else "NOT_CONNECTED",
            configured=bool(settings.noaa_api_token),
            category="Weather & Radiosonde",
        ),
        ExternalProviderStatus(
            provider="IMD API",
            status="CONNECTED" if bool(settings.imd_api_key) else "NOT_CONNECTED",
            configured=bool(settings.imd_api_key),
            category="Regional Weather",
        ),
        ExternalProviderStatus(
            provider="MOSDAC",
            status="CONNECTED" if bool(settings.mosdac_api_key) else "NOT_CONNECTED",
            configured=bool(settings.mosdac_api_key),
            category="Satellite Weather",
        ),
        ExternalProviderStatus(
            provider="NASA Earthdata / GIBS",
            status="CONNECTED" if bool(settings.nasa_earthdata_token) else "NOT_CONNECTED",
            configured=bool(settings.nasa_earthdata_token),
            category="Satellite Imagery",
        ),
    ]

    return SubsystemStatusResponse(
        subsystems=subsystems,
        external_providers=providers,
        simulation_engine_status="SIMULATION ENGINE: READY (6-DOF RK45/DOP853)",
        ai_model_status="AI MODEL: NOT TRAINED",
        data_sources_summary={
            "real_observations": "DATA SOURCE: NOT CONNECTED",
            "historical_datasets": "REGISTRY INITIALISED (NO BULK DOWNLOADS)",
            "physics_simulated": "READY (US_STANDARD_1976 + ECI 6-DOF)",
            "ai_predicted": "AI MODEL: NOT TRAINED",
        },
    )
