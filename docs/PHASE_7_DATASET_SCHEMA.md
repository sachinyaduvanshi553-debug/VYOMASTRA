# VYOMASTRA — Phase 7: Dataset Schema (SI Units)

Stored in Parquet (`train/part-000.parquet`, `validation/part-000.parquet`, `test/part-000.parquet`) with Snappy compression.
- **Identification**: `dataset_id`, `scenario_id`, `simulation_id`, `sample_index`, `simulation_time`, `mission_type`, `vehicle_id`, `scenario_category`.
- **Translational (ECI)**: `position_x/y/z` [m], `velocity_x/y/z` [m/s], `acceleration_x/y/z` [m/s²], `coordinate_frame = "ECI"`.
- **Rotational**: `quaternion_w/x/y/z` (Body-to-ECI scalar-first), `angular_velocity_p/q/r` [rad/s] (Body).
- **Vehicle & Aero**: `total_mass` [kg], `propellant_mass` [kg], `flight_phase`, `thrust` [N], `engine_active`, `drag_force` [N], `dynamic_pressure` [Pa], `air_relative_velocity` [m/s].
- **Atmosphere**: `altitude` [m], `temperature` [K], `pressure` [Pa], `density` [kg/m³], `wind_u/v/w` [m/s] (ENU), `environment_provider`.
- **Engineered Causal Features**: `vertical_speed`, `horizontal_speed`, `propellant_fraction`.
