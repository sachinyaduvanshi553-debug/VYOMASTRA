# VYOMASTRA — Research Foundation

This document tracks the 6 core research papers informing VYOMASTRA's engineering design.

## 1. 6-DOF Flight Dynamics Simulation of Launch Vehicles (2015)
- **Reference**: *A Six Degrees-of-Freedom Flight Dynamics Simulation Tool of Launch Vehicles*, JATM (2015) — https://jatm.com.br/jatm/article/view/433
- **Target Service**: `physics_engine` (Phase 3)
- **Key Learnings**: Modular separation of propulsion, aerodynamics, gravity, and atmosphere; quaternion attitude representation to avoid gimbal lock; ECI/ECEF/Body frame transformations.
- **Status**: Literature documented; implementation scheduled for Phase 3.

## 2. 6-DOF Trajectory Design & Hybrid Stage PSO Optimisation (2024)
- **Reference**: *Comprehensive Six-Degrees-of-Freedom Trajectory Design and Optimization of a Launch Vehicle with a Hybrid Last Stage Using the PSO Algorithm*, Applied Sciences (2024) — https://www.mdpi.com/2076-3417/14/9/3891
- **Target Service**: `optimization_service` (Phase 9)
- **Key Learnings**: Coupled vehicle-trajectory optimisation; Particle Swarm Optimisation (PSO) evaluated directly against the 6-DOF simulator with explicit path and terminal constraints.
- **Status**: Literature documented; implementation scheduled for Phase 9.

## 3. Physics-Informed Neural Networks with Exact Boundary Conditions (2026)
- **Reference**: *Physics-Informed Neural Networks for Spacecraft Trajectory Optimization with Exact Boundary Conditions* — https://arxiv.org/abs/2611.21933
- **Target Service**: `trajectory_service` (Phase 7)
- **Key Learnings**: Embedding governing equations and boundary conditions into neural network loss functions to enforce physical consistency.
- **Status**: Literature documented; implementation scheduled for Phase 7.

## 4. OPS-SAT Telemetry Anomaly Benchmark
- **Reference**: *The OPS-SAT Benchmark for Detecting Anomalies in Satellite Telemetry*, Scientific Data (2025) — https://www.nature.com/articles/s41597-025-05035-3
- **Target Service**: `anomaly_service` (Phase 8)
- **Key Learnings**: Standardized time-series anomaly evaluation (Precision, Recall, F1, PR-AUC); strict separation of satellite anomaly labels from synthetic rocket anomaly labels.
- **Status**: Registered in `data/manifests/dataset_registry.json`; implementation scheduled for Phase 8.

## 5. WeatherBench 2
- **Reference**: *WeatherBench 2: A Benchmark for the Next Generation of Data-Driven Global Weather Models*, JAMES (2024) — https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2023MS004019
- **Target Service**: `weather_service` (Phase 10)
- **Key Learnings**: Standardized atmospheric forecast verification against ERA5 and persistence/climatology baselines.
- **Status**: Registered; implementation scheduled for Phase 10.

## 6. CloudSEN12
- **Reference**: *CloudSEN12, a global dataset for semantic understanding of cloud and cloud shadow in Sentinel-2*, Scientific Data (2022) — https://www.nature.com/articles/s41597-022-01878-2
- **Target Service**: `vision_service` (Phase 10)
- **Key Learnings**: Pixel-level cloud/shadow segmentation benchmarks (IoU, Dice).
- **Status**: Registered; implementation scheduled for Phase 10.
