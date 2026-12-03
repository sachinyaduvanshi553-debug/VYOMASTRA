"""Atmospheric SI unit conversions and thermodynamic density calculation."""
from typing import Optional, Tuple
import math

R_EARTH_MEAN_M = 6356766.0
G0_M_S2 = 9.80665
R_DRY_AIR = 287.05287  # [J/(kg*K)]


def geopotential_to_geometric_m(geopotential_m: float) -> float:
    """Convert geopotential height h [m] to geometric altitude z [m]: z = R_E * h / (R_E - h)."""
    if geopotential_m >= R_EARTH_MEAN_M - 1.0:
        raise ValueError("Geopotential height exceeds physical Earth radius limit.")
    return (R_EARTH_MEAN_M * geopotential_m) / (R_EARTH_MEAN_M - geopotential_m)


def geopotential_energy_to_geometric_m(geopotential_m2_s2: float) -> float:
    """Convert ERA5 geopotential (m^2/s^2) to geometric altitude [m]."""
    h = geopotential_m2_s2 / G0_M_S2
    return geopotential_to_geometric_m(h)


def hpa_to_pa(pressure_hpa: float) -> float:
    """Convert hectopascals (hPa / mb) to Pascals (Pa)."""
    return pressure_hpa * 100.0


def celsius_to_kelvin(temp_c: float) -> float:
    """Convert degrees Celsius to Kelvin."""
    return temp_c + 273.15


def wind_speed_dir_to_uv(speed_m_s: float, direction_from_deg: float) -> Tuple[float, float]:
    """Convert meteorological wind (speed [m/s], direction FROM North clockwise [deg]) to (u_east, v_north)."""
    theta = math.radians(direction_from_deg)
    u_east = -speed_m_s * math.sin(theta)
    v_north = -speed_m_s * math.cos(theta)
    return u_east, v_north


def compute_moist_air_density(
    pressure_pa: float,
    temperature_k: float,
    relative_humidity_pct: Optional[float] = None,
) -> float:
    """Compute air density [kg/m^3] using ideal gas law (virtual temperature correction if RH given).

    Assumptions:
    - Magnus-Tetens saturation vapor pressure over liquid water when RH is provided.
    - Ideal gas constant for dry air R_d = 287.05287 J/(kg*K).
    """
    if temperature_k <= 0.0 or pressure_pa < 0.0:
        raise ValueError("Invalid pressure or temperature for density calculation.")
    if pressure_pa == 0.0:
        return 0.0

    if relative_humidity_pct is None:
        return pressure_pa / (R_DRY_AIR * temperature_k)

    rh_frac = max(0.0, min(1.0, relative_humidity_pct / 100.0))
    t_c = temperature_k - 273.15
    es_pa = 611.2 * math.exp((17.67 * t_c) / max(1.0, t_c + 243.5))
    e_pa = min(pressure_pa * 0.5, rh_frac * es_pa)
    # Virtual temperature T_v = T / (1 - (e/p)*(1 - 0.622))
    tv = temperature_k / (1.0 - (e_pa / pressure_pa) * 0.378)
    return pressure_pa / (R_DRY_AIR * tv)
