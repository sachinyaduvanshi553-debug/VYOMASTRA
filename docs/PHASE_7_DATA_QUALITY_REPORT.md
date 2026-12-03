# VYOMASTRA — Phase 7: Data Quality Report Specification

Every generated dataset automatically produces `reports/data_quality_report.json` containing:
1. **Schema Validation**: Verifies all 48 `FlightDatasetSample` columns are present.
2. **Numerical Quality**: Missing-value %, non-finite count, invalid mass (`<= 0`), invalid propellant (`< 0`), quaternion unit-norm error (`<= 1e-3`), monotonic `simulation_time`, duplicate sample count, and position/velocity finite-difference consistency.
3. **Leakage Check**: Verifies zero `scenario_id` / `simulation_id` overlap across `train`, `validation`, and `test`.
4. **Distributions**: Actual computed min/mean/max/std for duration, altitude, velocity, mass, density, temperature, and scenario category counts.
