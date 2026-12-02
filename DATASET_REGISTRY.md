# VYOMASTRA — Dataset Registry

Machine-readable manifest: [data/manifests/dataset_registry.json](./data/manifests/dataset_registry.json)

| Dataset | Category | Status | Credentials Required | Target Phase |
| :--- | :--- | :--- | :--- | :--- |
| Copernicus ERA5 | Historical Scientific Dataset | NOT DOWNLOADED | Yes (`COPERNICUS_CDS_API_KEY`) | Phase 4 |
| NOAA GFS | Real External Forecast | NOT CONNECTED | No | Phase 4 |
| NOAA IGRA | Real External Observation | NOT DOWNLOADED | No | Phase 4 |
| OPS-SAT Anomaly | Historical Scientific Dataset | NOT DOWNLOADED | No | Phase 8 |
| WeatherBench 2 | Historical Scientific Dataset | NOT DOWNLOADED | No | Phase 10 |
| CloudSEN12 | Historical Scientific Dataset | NOT DOWNLOADED | No | Phase 10 |

## Strict Data Provenance Policy
- No bulk archives are downloaded automatically.
- Historical reanalysis, real-time observations, forecasts, physics-simulated data, AI predictions, and synthetic training data are strictly separated and labelled.
