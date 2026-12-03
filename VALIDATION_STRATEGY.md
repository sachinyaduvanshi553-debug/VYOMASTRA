# VYOMASTRA — Scientific Validation Strategy

Every scientific subsystem must pass independent validation before being marked operational:

1. **6-DOF Physics Engine (Phase 3 — VERIFIED IN `backend/tests/test_physics_6dof.py`)**:
   - WGS84 geodetic ↔ ECEF round-trip accuracy (`< 1e-6` deg, `< 1e-3` m).
   - Quaternion orthogonality, determinant `+1`, and matrix round-trip (`< 1e-12`).
   - US Standard 1976 sea-level and tropopause verification.
   - Analytical equatorial free-fall (central gravity minus Earth rotation centrifugal term) within `0.5 m` over `10 s`.
   - `RK45` vs `DOP853` numerical convergence (`< 0.2%` apogee difference).
   - Planned: RocketPy external benchmark comparison.
2. **Atmosphere & Environment (Phase 4)**: US Standard 1976 analytical checks, ERA5 vs IGRA radiosonde profile comparison.
3. **AI Trajectory Prediction (Phase 7)**: Flight-level train/val/test split, MAE, RMSE, horizon-wise error, uncertainty calibration, and physics-consistency residuals.
4. **Anomaly Detection (Phase 8)**: OPS-SAT benchmark Precision, Recall, F1, PR-AUC, FPR; separate evaluation on synthetic rocket anomalies.
5. **Orbital Mechanics (Phase 9)**: Analytical Keplerian/Cartesian round-trips, Hohmann delta-v verification.
6. **Weather & Computer Vision (Phase 10)**: WeatherBench 2 baseline comparison; CloudSEN12 IoU, Dice, Precision, Recall.
