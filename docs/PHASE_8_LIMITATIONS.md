# VYOMASTRA — Phase 8 Limitations & Model Status

- **Model Training Status**: `AI MODEL: NOT TRAINED` — Kaggle notebooks (`kaggle/notebooks/01`–`10`) are ready for GPU execution, but no checkpoints have been trained in Kaggle yet; `/api/v1/ai/predict` returns HTTP `503` honestly.
- **Data Coverage**: Real-world ascent datasets (e.g. Zenodo Rocket Flight DB, SpaceX webcast) do not provide full 6-DOF attitude quaternions or angular rates; PINN is scoped to 1D vertical kinematics (`dh/dt = v_z`).
