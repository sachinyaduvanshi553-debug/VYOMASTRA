# VYOMASTRA — Phase 8B Limitations

1. **Small Independent Flight Count**: 8 SpaceX flights yield 6 train / 1 validation / 1 test flight; generalisation across diverse vehicles/orbits cannot be claimed from 1 held-out test flight.
2. **Sparse Feature Coverage**: Webcast OCR telemetry provides `elapsed_time_s`, `altitude_m`, and `velocity_m_s` only; full 6-DOF attitude, angular rates, thrust, and mass are absent.
3. **Kaggle Execution Pending**: Models remain `NOT_TRAINED` until notebooks `01`–`10` are executed on Kaggle GPU and checkpoints are copied to `artifacts/real_world_models/`.
