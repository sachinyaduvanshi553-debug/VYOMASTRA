"""US Standard Atmosphere 1976 (0-86 km) with exponential upper-atmosphere extension.

Units (SI):
- Geometric altitude: m
- Temperature: K
- Pressure: Pa
- Density: kg/m^3
- Speed of sound: m/s

Limitations:
- Below 86 km geometric altitude: standard 7-layer piecewise linear temperature profile.
- Above 86 km: simplified exponential scale-height decay (H = 7000 m); not a thermospheric
  model like NRLMSISE-00.
"""
from typing import Tuple
import numpy as np

R_EARTH_MEAN = 6356766.0  # [m]
G0 = 9.80665  # [m/s^2]
R_AIR = 287.05287  # Specific gas constant for dry air [J/(kg*K)]
GAMMA_AIR = 1.4  # Ratio of specific heats

# Geopotential altitude base [m], base temperature [K], lapse rate [K/m], base pressure [Pa]
_LAYERS = [
    (0.0, 288.15, -0.0065, 101325.0),
    (11000.0, 216.65, 0.0, 22632.06),
    (20000.0, 216.65, 0.0010, 5474.889),
    (32000.0, 228.65, 0.0028, 868.0187),
    (47000.0, 270.65, 0.0, 110.9063),
    (51000.0, 270.65, -0.0028, 66.93887),
    (71000.0, 214.65, -0.0020, 3.956420),
]


def us_standard_atmosphere_1976(altitude_m: float) -> Tuple[float, float, float, float]:
    """Compute (temperature_k, pressure_pa, density_kg_m3, speed_of_sound_m_s) at geometric altitude."""
    z = max(0.0, float(altitude_m))
    h = (R_EARTH_MEAN * z) / (R_EARTH_MEAN + z)  # Geopotential altitude [m]

    if h >= 84852.0:
        # Simplified exponential decay above 84.852 km geopotential (~86 km geometric)
        t_top = 186.8673
        p_86 = 0.37338
        scale_h = 7000.0
        p = p_86 * np.exp(-(h - 84852.0) / scale_h)
        rho = p / (R_AIR * t_top)
        a = np.sqrt(GAMMA_AIR * R_AIR * t_top)
        return float(t_top), float(p), float(rho), float(a)

    # Select layer
    h_b, t_b, lapse, p_b = _LAYERS[0]
    for layer in _LAYERS:
        if h >= layer[0]:
            h_b, t_b, lapse, p_b = layer
        else:
            break

    dh = h - h_b
    t = t_b + lapse * dh
    if abs(lapse) < 1e-12:
        p = p_b * np.exp(-G0 * dh / (R_AIR * t_b))
    else:
        p = p_b * (t_b / t) ** (G0 / (R_AIR * lapse))

    rho = p / (R_AIR * t)
    a = np.sqrt(GAMMA_AIR * R_AIR * t)
    return float(t), float(p), float(rho), float(a)
