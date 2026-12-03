# VYOMASTRA — Kaggle GPU Training Guide

1. **Upload Dataset to Kaggle**: Upload `data/real/kaggle_export/vyomastra_real_v1/` as a Kaggle Dataset named `vyomastra-real-v1`.
2. **Create Kaggle Notebook**: Import `kaggle/notebooks/01_real_data_exploration.ipynb` through `10_model_export.ipynb`.
3. **Enable GPU**: In Notebook Settings → Accelerator, select **GPU T4 x2** or **P100** (automatic CPU fallback included).
4. **Attach Dataset**: Add `vyomastra-real-v1` so it mounts at `/kaggle/input/vyomastra-real-v1/`.
5. **Run in Order**: Execute notebooks `01` → `10` sequentially.
6. **Resume Interrupted Training**: Checkpoints are saved periodically to `/kaggle/working/outputs/checkpoints/`.
7. **Download Artifacts**: Download `/kaggle/working/outputs/real_world_models/<model>/` (`model.pth`, `config.json`, `feature_schema.json`, `normalization.json`, `metrics.json`, `predictions.parquet`, `training_manifest.json`).
8. **Integrate into VYOMASTRA**: Copy the downloaded folders into `artifacts/real_world_models/` in your local VYOMASTRA repo.
