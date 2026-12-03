"""Checkpoint & feature-schema compatibility loader."""
import json
from pathlib import Path
from typing import Any, Dict, List


class ModelNotTrainedError(RuntimeError):
    pass


class SchemaCompatibilityError(ValueError):
    pass


def load_and_verify_model_bundle(
    artifacts_dir: Path,
    model_id: str,
    provided_features: List[str],
) -> Dict[str, Any]:
    mdir = artifacts_dir / model_id
    schema_path = mdir / "feature_schema.json"
    manifest_path = mdir / "manifest.json"
    if not manifest_path.exists() or not schema_path.exists():
        raise ModelNotTrainedError(
            f"Model '{model_id}' is NOT_TRAINED. Train in Kaggle and export checkpoint to {mdir}."
        )

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    expected = schema.get("input_features", [])
    missing = [f for f in expected if f not in provided_features]
    if missing:
        raise SchemaCompatibilityError(
            f"Feature schema mismatch for '{model_id}'; missing required features: {missing}"
        )

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {"manifest": manifest, "schema": schema}
