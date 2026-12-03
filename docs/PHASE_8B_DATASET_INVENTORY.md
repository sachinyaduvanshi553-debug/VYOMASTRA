# VYOMASTRA — Phase 8B Dataset Inventory

## 1. Continuous Time-Series Dataset (`data/real/kaggle_export/vyomastra_real_v1/`)
- **Source**: SpaceX Webcast Telemetry (`shahar603/Telemetry-Data`), License: `Unlicense`
- **Provenance Class**: `VIDEO_EXTRACTED` (Stage 1 ascent telemetry)
- **Independent Flights**: **8** (`ABS-2A`, `Bangabandhu-1`, `BulgariaSat-1`, `EchoStar 23`, `Eshail 2`, `FormoSat-5`, `GPS III SV01`, `Hispasat 30W-6`)
- **Total Observations**: **244,247** samples (`dt ≈ 0.03 s`)
- **Available Features**: `elapsed_time_s`, `altitude_m`, `velocity_m_s` (attitude quaternions, angular rates, thrust, mass are unavailable and left `null`).
- **Flight-Level Split (70/15/15)**:
  - Train: 6 flights (`train.parquet`)
  - Validation: 1 flight (`validation.parquet`)
  - Test: 1 flight (`test.parquet`)

## 2. Peak-Apogee Validation Dataset (`data/real/raw/rocket_flight_database/`)
- **Source**: Zenodo Rocket Flight Database (`v1.2.0`, CC-BY-4.0)
- **Content**: **28** flights of **peak-apogee records** (`apogee_real_ft`, `apogee_rasaero_ft`, `apogee_thiswork_ft`, `peak_mach`), NOT continuous time-series telemetry. Kept strictly separate from time-series training.
