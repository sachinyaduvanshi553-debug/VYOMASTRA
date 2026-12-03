# VYOMASTRA — Unified Atmospheric Profile Schema (SI Units)

## AtmosphericLevel Fields
| Field | Unit | Description |
| :--- | :--- | :--- |
| `altitude_m` | `m` | Geometric altitude above MSL |
| `geopotential_altitude_m` | `m` | Optional geopotential height |
| `temperature_k` | `K` | Air temperature (optional; None if missing) |
| `pressure_pa` | `Pa` | Static pressure (optional) |
| `density_kg_m3` | `kg/m³` | Air density (computed via ideal gas / virtual temp if missing) |
| `relative_humidity_pct` | `%` | Relative humidity (0–100%) |
| `wind_u_m_s` | `m/s` | Eastward wind (+East in local ENU) |
| `wind_v_m_s` | `m/s` | Northward wind (+North in local ENU) |
| `wind_w_m_s` | `m/s` | Vertical wind (+Up in local ENU) |
| `quality_flag` | string | Level-level quality indicator |

Missing values remain `None` (`null` in JSON) and are never silently replaced with arbitrary constants.
