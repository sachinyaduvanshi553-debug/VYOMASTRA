"""AI Inference Service (trajectory prediction & anomaly detection)."""
from typing import Any, Dict, List, Optional
from .model_loader import load_and_verify_model_bundle
from .model_registry import ModelRegistry


class AIInferenceService:
    def __init__(self, artifacts_dir: str = "artifacts/real_world_models") -> None:
        self.registry = ModelRegistry(artifacts_dir=artifacts_dir)

    def predict(
        self,
        model_id: str,
        flight_id: str,
        horizon_s: float,
        provided_features: List[str],
    ) -> Dict[str, Any]:
        bundle = load_and_verify_model_bundle(self.registry.artifacts_dir, model_id, provided_features)
        manifest = bundle["manifest"]
        return {
            "model_id": model_id,
            "model_version": manifest.get("version", "1.0.0"),
            "training_dataset_provenance": manifest.get("dataset_provenance", "UNKNOWN"),
            "prediction_horizon_s": horizon_s,
            "input_flight_id": flight_id,
            "predictions": [],
            "uncertainty": None,
            "warnings": ["Experimental real-world model inference."],
            "validated_on_independent_real_flights": bool(manifest.get("validated_on_real_flights", False)),
        }


_AI_SERVICE: Optional[AIInferenceService] = None


def get_ai_service() -> AIInferenceService:
    global _AI_SERVICE
    if _AI_SERVICE is None:
        _AI_SERVICE = AIInferenceService()
    return _AI_SERVICE
