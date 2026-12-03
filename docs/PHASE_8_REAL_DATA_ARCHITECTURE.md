# VYOMASTRA — Phase 8 Real Data Architecture

- `backend/services/real_data/`: Source adapters (`RocketFlightDatabaseSource`, `SpaceXTelemetrySource`, `NASASoundingRocketSource`, `SpaceTrackOrbitalSource`), SHA-256 raw manifest registry, cleaning/stage segmentation, provenance validation, and Kaggle Parquet export.
- `kaggle/`: Independent Kaggle GPU notebooks (`01`–`10`), PyTorch model definitions (`LSTM`, `GRU`, `Transformer`, `PINN`, `Autoencoder`), and YAML configs.
- `backend/services/ai_prediction/`: Checkpoint loader enforcing feature-schema compatibility and honest `NOT_TRAINED` reporting until Kaggle checkpoints are exported to `artifacts/real_world_models/`.
