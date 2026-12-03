"""Kaggle-compatible path and device configuration (no hardcoded Windows paths)."""
import os
from pathlib import Path


def get_kaggle_paths():
    in_kaggle = Path("/kaggle/input").exists()
    input_dir = Path(os.environ.get("VYOMASTRA_INPUT_DIR", "/kaggle/input/vyomastra-real-v1" if in_kaggle else "data/real/kaggle_export/vyomastra_real_v1"))
    work_dir = Path(os.environ.get("VYOMASTRA_WORK_DIR", "/kaggle/working/outputs" if in_kaggle else "kaggle/outputs"))
    for sub in ("checkpoints", "metrics", "predictions", "plots", "reports"):
        (work_dir / sub).mkdir(parents=True, exist_ok=True)
    return {"input_dir": input_dir, "work_dir": work_dir}
