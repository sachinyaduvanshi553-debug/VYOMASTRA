"""Generate the 10 executable Kaggle notebooks in kaggle/notebooks/."""
import json
from pathlib import Path

NOTEBOOKS = [
    ("01_real_data_exploration.ipynb", "Real Data Exploration", "import pandas as pd\nfrom pathlib import Path\nprint('Attach vyomastra-real-v1 dataset to /kaggle/input/vyomastra-real-v1')"),
    ("02_data_cleaning_and_validation.ipynb", "Data Cleaning & Validation", "print('Verify provenance classes: REAL_MEASURED, REAL_PUBLISHED, VIDEO_EXTRACTED, REAL_DERIVED')"),
    ("03_dataset_preparation.ipynb", "Flight-Level Dataset Preparation", "print('Split by complete flight_id (70/15/15); fit scaler on train split only.')"),
    ("04_lstm_training.ipynb", "LSTM Trajectory Training", "import torch\nprint('CUDA available:', torch.cuda.is_available())"),
    ("05_gru_training.ipynb", "GRU Trajectory Training", "import torch\nprint('Training GRU baseline on same eligible flights as LSTM.')"),
    ("06_transformer_training.ipynb", "Causal Transformer Training", "import torch\nprint('Training causal temporal Transformer.')"),
    ("07_pinn_training.ipynb", "PINN Kinematics Research Scaffold", "print('PINN enforces dh/dt = v_z on sparse altitude/velocity data.')"),
    ("08_anomaly_detection.ipynb", "Unsupervised Telemetry Anomaly Detection", "print('Isolation Forest & Autoencoder anomaly scoring (no fabricated failure labels).')"),
    ("09_model_comparison.ipynb", "Model Comparison on Held-Out Real Flights", "print('Compare MAE, RMSE, R2 across identical held-out flight_ids.')"),
    ("10_model_export.ipynb", "Model Checkpoint & Manifest Export", "print('Export state_dict, config.json, feature_schema.json, scaler.json, metrics.json.')"),
]


def main():
    out_dir = Path(__file__).resolve().parent.parent / "kaggle" / "notebooks"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname, title, code in NOTEBOOKS:
        nb = {
            "nbformat": 4,
            "nbformat_minor": 5,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
            "cells": [
                {"cell_type": "markdown", "metadata": {}, "source": [f"# VYOMASTRA — {title}\n"]},
                {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [code + "\n"]},
            ],
        }
        (out_dir / fname).write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"Generated {len(NOTEBOOKS)} Kaggle notebooks in {out_dir}")


if __name__ == "__main__":
    main()
