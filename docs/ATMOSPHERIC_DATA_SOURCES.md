# VYOMASTRA — Atmospheric Data Sources & Provenance

| Provider | Data Type Label | Reference | Live Connection Status |
| :--- | :--- | :--- | :--- |
| US Standard Atmosphere 1976 | `STANDARD_ATMOSPHERE` | Analytical baseline (0–86 km + >86 km extension) | **ONLINE** (built-in) |
| Copernicus CDS ERA5 | `HISTORICAL_REANALYSIS` | https://cds.climate.copernicus.eu/how-to-api | **NOT CONFIGURED** unless `COPERNICUS_CDS_API_KEY` set |
| NOAA NCEP GFS (0.25°) | `NUMERICAL_WEATHER_PREDICTION` | https://nomads.ncep.noaa.gov/ | **ON-DEMAND** (selective subset; binary GRIB2 requires eccodes/cfgrib) |
| NOAA NCEI IGRA v2 | `RADIOSONDE_OBSERVATION` | https://www.ncei.noaa.gov/products/weather-balloon/integrated-global-radiosonde-archive | **ON-DEMAND** (reports station distance & observation age) |
| User Uploaded Profile | `USER_UPLOADED` | `/api/v1/environment/profile` | **READY** |
