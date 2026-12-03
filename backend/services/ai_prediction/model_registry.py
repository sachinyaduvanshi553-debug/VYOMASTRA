"""Model Registry for exported Kaggle real-world AI checkpoints."""
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

MODEL_IDS = ["lstm", "gru", "transformer", "pinn", "anomaly_detection"]


class ModelRegistry:
    def __init__(self, artifacts_dir: str = "artifacts/real_world_models") -> None:
        self.artifacts_dir = Path(artifacts_dir)
        for m in MODEL_IDS:
            (self.artifacts_dir / m).mkdir(parents=True, exist_ok=True)

    def list_models(self) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for m in MODEL_IDS:
            mdir = self.artifacts_dir / m
            manifest_path = mdir / "manifest.json"
            if manifest_path.exists():
                try:
                    data = json.loads(manifest_path.read_text(encoding="utf-8"))
                    out.append({"model_id": m, "status": "TRAINED", **data})
                    continue
                except Exception:
                    pass
            out.append({
                "model_id": m,
                "status": "NOT_TRAINED",
                "version": None,
                "training_dataset_provenance": None,
                "validated_on_real_flights": False,
                "details": f"No exported Kaggle checkpoint found in artifacts/real_world_models/{m}/.",
            })
        return out

    def get_model(self, model_id: str) -> Optional[Dict[str, Any]]:
        for m in self.list_models():
            if m["model_id"] == model_id:
                return m
        return None

    def get_metrics(self, model_id: str) -> Dict[str, Any]:
        mpath = self.artifacts_dir / model_id / "metrics.json"
        if not mpath.exists():
            return {"model_id": model_id, "status": "NOT_TRAINED", "metrics": None}
        return {"model_id": model_id, "status": "TRAINED", "metrics": json.loads(mpath.read_text(encoding="utf-8"))}
