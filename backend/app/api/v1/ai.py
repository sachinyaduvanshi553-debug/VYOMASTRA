"""AI Model Registry & Inference API endpoints (Phase 8)."""
from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from services.ai_prediction import get_ai_service
from services.ai_prediction.model_loader import ModelNotTrainedError, SchemaCompatibilityError

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])


class PredictRequest(BaseModel):
    model_id: str = "lstm"
    flight_id: str
    horizon_s: float = Field(default=30.0, gt=0.0)
    provided_features: List[str] = Field(default_factory=lambda: ["elapsed_time_s", "altitude_m", "velocity_m_s"])


@router.get("/models", summary="List AI models and their real-world training status")
def list_models() -> List[Dict[str, Any]]:
    return get_ai_service().registry.list_models()


@router.get("/models/{model_id}", summary="Get AI model details")
def get_model(model_id: str) -> Dict[str, Any]:
    m = get_ai_service().registry.get_model(model_id)
    if not m:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model ID not found.")
    return m


@router.get("/models/{model_id}/metrics", summary="Get AI model evaluation metrics")
def get_model_metrics(model_id: str) -> Dict[str, Any]:
    return get_ai_service().registry.get_metrics(model_id)


@router.post("/predict", summary="Run trajectory prediction using exported Kaggle checkpoint")
def predict_trajectory(payload: PredictRequest) -> Dict[str, Any]:
    try:
        return get_ai_service().predict(
            payload.model_id, payload.flight_id, payload.horizon_s, payload.provided_features
        )
    except ModelNotTrainedError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except SchemaCompatibilityError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.post("/anomaly-detection", summary="Run telemetry anomaly detection using exported checkpoint")
def detect_anomalies(payload: PredictRequest) -> Dict[str, Any]:
    try:
        return get_ai_service().predict(
            "anomaly_detection", payload.flight_id, payload.horizon_s, payload.provided_features
        )
    except ModelNotTrainedError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except SchemaCompatibilityError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
