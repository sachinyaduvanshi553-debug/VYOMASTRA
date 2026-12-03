# VYOMASTRA — Phase 7: AI Trajectory Dataset Design

## 1. Prediction Problem Formulation
Given a historical window of length $T_{\text{hist}}$ (configurable: 10s, 30s, 60s) of causal 6-DOF state & environmental features, predict future trajectory states $[r_{\text{ECI}}, v_{\text{ECI}}, q_{B\to I}]$ at multi-horizon targets $H \in \{15\text{s}, 30\text{s}, 60\text{s}, 120\text{s}, 300\text{s}\}$.

## 2. Supported Future Model Architectures (Phase 8+)
- **LSTM** (baseline sequence-to-horizon)
- **GRU**
- **Transformer / Temporal Fusion Transformer**
- **Physics-Informed Neural Network (PINN)** (embedding 6-DOF EOM residuals)
- **Current Status**: `AI MODEL: NOT TRAINED` (Phase 7 establishes the dataset only).

## 3. Leakage Prevention & Normalization
- Splits are performed strictly at the **complete scenario/simulation level** (70% train / 15% validation / 15% test), never by random row sampling.
- Normalization scalers (`manifests/scaler.json`) are fitted **exclusively on `train`**.
- Automated leakage checks verify zero `scenario_id` or `simulation_id` overlap across splits.

## 4. Planned Evaluation Metrics & Synthetic-to-Real Limitation
- Planned metrics: MAE, RMSE, horizon-wise position/velocity/attitude error, uncertainty calibration, physics-consistency residuals, and inference latency.
- **Limitation**: Synthetic trajectories generated from `VYM-EDU-1` do not establish real-world launch vehicle prediction accuracy; sim-to-real transfer requires real flight telemetry calibration.
