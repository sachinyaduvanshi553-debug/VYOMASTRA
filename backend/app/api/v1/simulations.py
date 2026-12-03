"""6-DOF Simulation execution, Parquet persistence, retrieval, and validation API endpoints."""
from collections import OrderedDict
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.vehicle import Vehicle
from app.schemas.simulation import (
    SimulationMetadataResponse,
    SimulationResultsResponse,
    SimulationRunRequest,
    SimulationRunResponse,
    SimulationValidationResponse,
)
from services.atmospheric_data import get_atmospheric_service
from services.mission_service import service as mission_service
from services.physics_engine import (
    AeroConfig,
    AeroParameters,
    EnvironmentConfig,
    MissionLaunchConfig,
    SimulationConfig,
    SimulationResult,
    SolverConfig,
    StageParameters,
    StageSpec,
    VehicleParameters,
    run_6dof_simulation,
    run_simulation,
)
from services.physics_engine.validation import validate_simulation_result
from services.telemetry import get_telemetry_service
from services.telemetry.processing import records_to_api_samples
from services.telemetry.storage import TelemetryCorruptError, TelemetryNotFoundError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/simulations", tags=["Simulations"])

# Optional in-memory read cache; Parquet storage is the authoritative durable store
MAX_CACHE_SIMULATIONS = 25
_SIMULATION_CACHE: OrderedDict[str, SimulationResult] = OrderedDict()


def _resolve_complete_vehicle(payload: SimulationRunRequest, db: Session) -> Vehicle:
    vehicle = None
    if payload.mission_id:
        mission = mission_service.get_mission(db, payload.mission_id)
        if not mission:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found.")
        if mission.vehicle_id:
            vehicle = db.query(Vehicle).filter(Vehicle.id == mission.vehicle_id).first()
        if not vehicle:
            vehicle = db.query(Vehicle).filter(Vehicle.name == mission.vehicle_name).first()
    elif payload.vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first()
    elif payload.vehicle_name:
        vehicle = db.query(Vehicle).filter(Vehicle.name == payload.vehicle_name).first()
    else:
        vehicle = db.query(Vehicle).filter(Vehicle.is_complete_6dof_model.is_(True)).first()

    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No matching vehicle found.")

    if not vehicle.is_complete_6dof_model:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Vehicle '{vehicle.name}' is an incomplete reference preset "
                f"(unavailable: {', '.join(vehicle.unavailable_parameters)}). "
                "Select 'VYM-EDU-1 (Educational 6-DOF Reference)' or a complete custom vehicle."
            ),
        )
    return vehicle


def _build_vehicle_parameters(vehicle: Vehicle, payload_mass_kg: float) -> VehicleParameters:
    stages = [
        StageParameters(
            stage_number=int(st["stage_number"]),
            name=str(st["name"]),
            dry_mass_kg=float(st["dry_mass_kg"]),
            propellant_mass_kg=float(st["propellant_mass_kg"]),
            thrust_vac_n=float(st["thrust_vac_kn"]) * 1000.0,
            thrust_sl_n=float(st["thrust_sl_kn"]) * 1000.0,
            isp_vac_s=float(st["isp_vac_s"]),
            isp_sl_s=float(st["isp_sl_s"]),
            burn_duration_s=float(st["burn_duration_s"]),
            length_m=float(vehicle.length_m or 10.0) / max(1, vehicle.num_stages),
            diameter_m=float(vehicle.diameter_m or 1.2),
        )
        for st in vehicle.stages
    ]
    aero_dict = vehicle.aerodynamic_coefficients or {}
    aero = AeroParameters(
        reference_area_m2=float(vehicle.reference_area_m2 or 1.0),
        reference_length_m=float(vehicle.length_m or 10.0),
        cd_subsonic=float(aero_dict.get("cd_subsonic", 0.28)),
        cd_transonic_peak=float(aero_dict.get("cd_transonic_peak", 0.58)),
        cd_supersonic=float(aero_dict.get("cd_supersonic", 0.34)),
        cn_alpha=float(aero_dict.get("cn_alpha", 2.8)),
        static_margin_m=float(aero_dict.get("static_margin_m", 0.8)),
        damping_coeff=float(aero_dict.get("damping_coeff", 0.35)),
    )
    return VehicleParameters(
        name=vehicle.name,
        stages=stages,
        aerodynamics=aero,
        payload_mass_kg=payload_mass_kg,
        parameter_source=vehicle.data_source,
        operational_vehicle=False,
        flight_certified=False,
    )


def _load_result_from_cache_or_parquet(simulation_id: str) -> SimulationResult:
    cached = _SIMULATION_CACHE.get(simulation_id)
    if cached is not None:
        return cached

    telemetry_svc = get_telemetry_service()
    try:
        meta, records = telemetry_svc.storage.load(simulation_id)
    except TelemetryNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation ID not found.")
    except TelemetryCorruptError as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))

    restored = SimulationResult(
        simulation_id=meta.simulation_id,
        status=meta.status,
        start_time_utc=meta.start_time_utc,
        end_time_utc=meta.end_time_utc,
        data_category=meta.data_category,
        vehicle_name=meta.vehicle_name,
        solver_info=meta.solver_info,
        summary=meta.summary,
        events=meta.events,
        warnings=meta.warnings,
        samples=records_to_api_samples(records),
    )
    _SIMULATION_CACHE[simulation_id] = restored
    if len(_SIMULATION_CACHE) > MAX_CACHE_SIMULATIONS:
        _SIMULATION_CACHE.popitem(last=False)
    return restored


@router.post("", response_model=SimulationMetadataResponse, status_code=status.HTTP_201_CREATED, summary="Create, execute, and persist a 6-DOF simulation")
def create_and_run_simulation(payload: SimulationRunRequest, db: Session = Depends(get_db)) -> SimulationMetadataResponse:
    vehicle = _resolve_complete_vehicle(payload, db)
    vehicle_params = _build_vehicle_parameters(vehicle, payload.payload_mass_kg)
    mission_cfg = MissionLaunchConfig(
        latitude_deg=payload.latitude_deg,
        longitude_deg=payload.longitude_deg,
        launch_altitude_m=payload.launch_altitude_m,
        launch_azimuth_deg=payload.launch_azimuth_deg,
        launch_elevation_deg=payload.launch_elevation_deg,
        mission_id=payload.mission_id,
    )

    profile = None
    env_model_name = "US_STANDARD_1976"
    if payload.environment_profile_id:
        profile = get_atmospheric_service().get_profile(payload.environment_profile_id)
        if not profile:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Atmospheric profile ID not found.")
        env_model_name = f"{profile.metadata.provider} ({profile.metadata.data_type})"

    env_cfg = EnvironmentConfig(
        atmosphere_model=env_model_name,
        gravity_model="CENTRAL_J2" if payload.include_j2 else "CENTRAL",
        atmospheric_profile=profile,
    )
    solver_cfg = SolverConfig(
        duration_s=payload.duration_s,
        integrator=payload.integrator,
        rtol=payload.rtol,
        atol=payload.atol,
        sample_dt_s=payload.sample_dt_s,
    )

    logger.info("Executing 6-DOF simulation: vehicle=%s env=%s", vehicle.name, env_model_name)
    result = run_simulation(mission_cfg, vehicle_params, env_cfg, solver_cfg)

    # Durable Parquet persistence & WebSocket publishing
    telemetry_svc = get_telemetry_service()
    telemetry_svc.persist_and_publish(
        result,
        environment_model=env_model_name,
        mission_id=payload.mission_id,
        vehicle_id=vehicle.id,
    )

    _SIMULATION_CACHE[result.simulation_id] = result
    if len(_SIMULATION_CACHE) > MAX_CACHE_SIMULATIONS:
        _SIMULATION_CACHE.popitem(last=False)

    return SimulationMetadataResponse(
        simulation_id=result.simulation_id,
        status=result.status,
        start_time_utc=result.start_time_utc,
        end_time_utc=result.end_time_utc,
        data_category=result.data_category,
        vehicle_name=result.vehicle_name,
        solver_info=result.solver_info,
        summary=result.summary,
        events=result.events,
        warnings=result.warnings,
    )


@router.get("/{simulation_id}", response_model=SimulationMetadataResponse, summary="Get simulation status and metadata")
def get_simulation_metadata(simulation_id: str) -> SimulationMetadataResponse:
    result = _load_result_from_cache_or_parquet(simulation_id)
    return SimulationMetadataResponse(
        simulation_id=result.simulation_id,
        status=result.status,
        start_time_utc=result.start_time_utc,
        end_time_utc=result.end_time_utc,
        data_category=result.data_category,
        vehicle_name=result.vehicle_name,
        solver_info=result.solver_info,
        summary=result.summary,
        events=result.events,
        warnings=result.warnings,
    )


@router.get("/{simulation_id}/results", response_model=SimulationResultsResponse, summary="Get simulation telemetry results")
def get_simulation_results(simulation_id: str) -> SimulationResultsResponse:
    result = _load_result_from_cache_or_parquet(simulation_id)
    return SimulationResultsResponse(
        simulation_id=result.simulation_id,
        status=result.status,
        start_time_utc=result.start_time_utc,
        end_time_utc=result.end_time_utc,
        data_category=result.data_category,
        vehicle_name=result.vehicle_name,
        solver_info=result.solver_info,
        summary=result.summary,
        events=result.events,
        warnings=result.warnings,
        samples=result.samples,
    )


@router.post("/{simulation_id}/validate", response_model=SimulationValidationResponse, summary="Validate simulation numerical consistency")
def validate_simulation(simulation_id: str) -> SimulationValidationResponse:
    result = _load_result_from_cache_or_parquet(simulation_id)
    report = validate_simulation_result(result)
    result.validation_metadata = report
    return SimulationValidationResponse(simulation_id=simulation_id, **report)


@router.post("/run", response_model=SimulationRunResponse, summary="Synchronous 6-DOF trajectory simulation (legacy shortcut)")
def run_simulation_shortcut(payload: SimulationRunRequest, db: Session = Depends(get_db)) -> SimulationRunResponse:
    vehicle = _resolve_complete_vehicle(payload, db)
    stages = [
        StageSpec(
            stage_number=int(st["stage_number"]),
            name=str(st["name"]),
            dry_mass_kg=float(st["dry_mass_kg"]),
            propellant_mass_kg=float(st["propellant_mass_kg"]),
            thrust_vac_n=float(st["thrust_vac_kn"]) * 1000.0,
            thrust_sl_n=float(st["thrust_sl_kn"]) * 1000.0,
            isp_vac_s=float(st["isp_vac_s"]),
            isp_sl_s=float(st["isp_sl_s"]),
            burn_duration_s=float(st["burn_duration_s"]),
            length_m=float(vehicle.length_m or 10.0) / max(1, vehicle.num_stages),
            diameter_m=float(vehicle.diameter_m or 1.2),
        )
        for st in vehicle.stages
    ]
    aero_dict = vehicle.aerodynamic_coefficients or {}
    aero_cfg = AeroConfig(
        reference_area_m2=float(vehicle.reference_area_m2 or 1.0),
        reference_length_m=float(vehicle.length_m or 10.0),
        cd_subsonic=float(aero_dict.get("cd_subsonic", 0.28)),
        cd_transonic_peak=float(aero_dict.get("cd_transonic_peak", 0.58)),
        cd_supersonic=float(aero_dict.get("cd_supersonic", 0.34)),
        cn_alpha=float(aero_dict.get("cn_alpha", 2.8)),
        static_margin_m=float(aero_dict.get("static_margin_m", 0.8)),
        damping_coeff=float(aero_dict.get("damping_coeff", 0.35)),
    )
    sim_cfg = SimulationConfig(
        latitude_deg=payload.latitude_deg,
        longitude_deg=payload.longitude_deg,
        launch_altitude_m=payload.launch_altitude_m,
        launch_azimuth_deg=payload.launch_azimuth_deg,
        launch_elevation_deg=payload.launch_elevation_deg,
        payload_mass_kg=payload.payload_mass_kg,
        duration_s=payload.duration_s,
        integrator=payload.integrator,
        rtol=payload.rtol,
        atol=payload.atol,
        sample_dt_s=payload.sample_dt_s,
        include_j2=payload.include_j2,
    )
    result = run_6dof_simulation(sim_cfg, stages, aero_cfg)
    return SimulationRunResponse(vehicle_name=vehicle.name, **result)
