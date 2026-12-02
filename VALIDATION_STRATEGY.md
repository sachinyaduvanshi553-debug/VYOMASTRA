# VYOMASTRA — Scientific Validation Strategy

Every scientific subsystem must pass independent validation before being marked operational:

1. **6-DOF Physics Engine (Phase 3)**: Analytical free-fall/drag/Tsiolkovsky test cases, RK45 vs DOP853 convergence checks, quaternion unit-norm preservation, coordinate frame round-trip tests, and RocketPy reference comparison.
2. **Atmosphere & Environment (Phase 4)**: US Standard 1976 analytical checks, ERA5 vs IGRA radiosonde profile comparison.
3. **AI Trajectory Prediction (Phase 7)**: Flight-level train/val/test split, MAE, RMSE, horizon-wise error, uncertainty calibration, and physics-consistency residuals.
4. **Anomaly Detection (Phase 8)**: OPS-SAT benchmark Precision, Recall, F1, PR-AUC, FPR; separate evaluation on synthetic rocket anomalies.
5. **Orbital Mechanics (Phase 9)**: Analytical Keplerian/Cartesian round-trips, Hohmann delta-v verification.
6. **Weather & Computer Vision (Phase 10)**: WeatherBench 2 baseline comparison; CloudSEN12 IoU, Dice, Precision, Recall.
