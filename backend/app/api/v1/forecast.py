"""VYOMASTRA Phase 28 forecasting API."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from services.trajectory_forecasting import (
    VyomastraInferenceEngine,
    TelemetryValidationError,
)

router = APIRouter(
    prefix="/forecast",
    tags=["Trajectory Forecasting"],
)

engine = VyomastraInferenceEngine()


class TelemetryPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    elapsed_time_s: float
    altitude_m: float
    velocity_m_s: float


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    telemetry: List[TelemetryPoint] = Field(
        ..., min_length=60, max_length=10000
    )

    flight_id: Optional[str] = None


def execute_forecast(request, horizon=None):
    try:
        telemetry = [
            point.model_dump()
            for point in request.telemetry
        ]

        import pandas as pd
        dataframe = pd.DataFrame(telemetry)

        if horizon is None:
            result = engine.predict(dataframe)
        else:
            result = engine.forecast_one(dataframe, horizon)

        result["flight_id"] = request.flight_id
        return result

    except TelemetryValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@router.get("/health")
def forecast_health():
    return {
        "platform": "VYOMASTRA",
        "status": "healthy",
        "engine": "initialized",
        "supported_horizons": ["1s", "5s"],
    }


@router.get("/metadata")
def forecast_metadata():
    return {
        "platform": "VYOMASTRA",
        "version": "1.0.0",
        "models": {
            "1s": {"name": "HUBER_40", "window": 40},
            "5s": {"name": "OLS_50", "window": 50},
        },
        "inputs": [
            "elapsed_time_s",
            "altitude_m",
            "velocity_m_s",
        ],
        "limitations": [
            "Predictions cover altitude and speed magnitude only.",
            "Empirical intervals are not physical safety bounds.",
            "Not certified for flight control.",
        ],
    }


@router.post("")
def forecast(request: ForecastRequest):
    return execute_forecast(request)


@router.post("/1s")
def forecast_1s(request: ForecastRequest):
    return execute_forecast(request, "1s")


@router.post("/5s")
def forecast_5s(request: ForecastRequest):
    return execute_forecast(request, "5s")
