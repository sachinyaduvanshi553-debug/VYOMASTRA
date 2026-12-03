"""Environmental state container and wind-aware profile evaluator."""
from dataclasses import dataclass, field
from typing import Any, Optional
import math
import numpy as np

from ..core.constants import GAMMA_AIR, R_AIR_J_KG_K
from ..core.transformations import ecef_to_eci, enu_to_ecef_matrix
from .atmosphere import us_standard_atmosphere_1976


@dataclass
class EnvironmentConfig:
    """Environment model configuration supporting US76 and validated atmospheric profiles."""

    atmosphere_model: str = "US_STANDARD_1976"
    gravity_model: str = "CENTRAL_J2"
    wind_eci_m_s: tuple = (0.0, 0.0, 0.0)
    atmospheric_profile: Optional[Any] = field(default=None, repr=False)


@dataclass
class EnvironmentState:
    """Instantaneous atmospheric & wind state (SI units)."""

    altitude_m: float
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    speed_of_sound_m_s: float
    wind_u_m_s: float
    wind_v_m_s: float
    wind_w_m_s: float
    wind_eci_m_s: np.ndarray
    provider_name: str
    quality_flag: str


def evaluate_environment(
    altitude_m: float,
    cfg: EnvironmentConfig,
    lat_deg: float = 0.0,
    lon_deg: float = 0.0,
    t_s: float = 0.0,
) -> EnvironmentState:
    """Evaluate atmospheric state at (altitude_m, lat_deg, lon_deg, t_s) with ENU->ECI wind transform."""
    if cfg.atmospheric_profile is None:
        t_k, p_pa, rho, a_sound = us_standard_atmosphere_1976(altitude_m)
        return EnvironmentState(
            altitude_m=float(altitude_m),
            temperature_k=t_k,
            pressure_pa=p_pa,
            density_kg_m3=rho,
            speed_of_sound_m_s=a_sound,
            wind_u_m_s=0.0,
            wind_v_m_s=0.0,
            wind_w_m_s=0.0,
            wind_eci_m_s=np.array(cfg.wind_eci_m_s, dtype=np.float64),
            provider_name="US_STANDARD_1976",
            quality_flag="ANALYTICAL_US76",
        )

    from services.atmospheric_data.processing.vertical_interpolation import interpolate_profile_at_altitude

    pt = interpolate_profile_at_altitude(
        cfg.atmospheric_profile, altitude_m, us_standard_atmosphere_1976
    )
    a_sound = math.sqrt(GAMMA_AIR * R_AIR_J_KG_K * pt.temperature_k)

    # Transform local meteorological wind (ENU: +East, +North, +Up) -> ECEF -> ECI
    w_enu = np.array([pt.wind_u_m_s, pt.wind_v_m_s, pt.wind_w_m_s], dtype=np.float64)
    if float(np.linalg.norm(w_enu)) > 0.0:
        w_ecef = enu_to_ecef_matrix(lat_deg, lon_deg) @ w_enu
        w_eci = ecef_to_eci(w_ecef, t_s)
    else:
        w_eci = np.array(cfg.wind_eci_m_s, dtype=np.float64)

    return EnvironmentState(
        altitude_m=float(altitude_m),
        temperature_k=pt.temperature_k,
        pressure_pa=pt.pressure_pa,
        density_kg_m3=pt.density_kg_m3,
        speed_of_sound_m_s=a_sound,
        wind_u_m_s=pt.wind_u_m_s,
        wind_v_m_s=pt.wind_v_m_s,
        wind_w_m_s=pt.wind_w_m_s,
        wind_eci_m_s=w_eci,
        provider_name=cfg.atmospheric_profile.metadata.provider,
        quality_flag=pt.quality_flag,
    )
