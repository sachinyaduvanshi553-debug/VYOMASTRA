"""US Standard Atmosphere 1976 (0-86 km) with exponential upper-atmosphere extension."""
from typing import Tuple
import numpy as np
from ..core.constants import GAMMA_AIR, G0_M_S2, R_AIR_J_KG_K, R_EARTH_MEAN_M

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
    """Return (temperature_k, pressure_pa, density_kg_m3, speed_of_sound_m_s) at geometric altitude [m]."""
    z = max(0.0, float(altitude_m))
    h = (R_EARTH_MEAN_M * z) / (R_EARTH_MEAN_M + z)

    if h >= 84852.0:
        t_top = 186.8673
        p_86 = 0.37338
        p = p_86 * np.exp(-(h - 84852.0) / 7000.0)
        rho = p / (R_AIR_J_KG_K * t_top)
        a = np.sqrt(GAMMA_AIR * R_AIR_J_KG_K * t_top)
        return float(t_top), float(p), float(rho), float(a)

    h_b, t_b, lapse, p_b = _LAYERS[0]
    for layer in _LAYERS:
        if h >= layer[0]:
            h_b, t_b, lapse, p_b = layer
        else:
            break

    dh = h - h_b
    t = t_b + lapse * dh
    if abs(lapse) < 1e-12:
        p = p_b * np.exp(-G0_M_S2 * dh / (R_AIR_J_KG_K * t_b))
    else:
        p = p_b * (t_b / t) ** (G0_M_S2 / (R_AIR_J_KG_K * lapse))

    rho = p / (R_AIR_J_KG_K * t)
    a = np.sqrt(GAMMA_AIR * R_AIR_J_KG_K * t)
    return float(t), float(p), float(rho), float(a)
