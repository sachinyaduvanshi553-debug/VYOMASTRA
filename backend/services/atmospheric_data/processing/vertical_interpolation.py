"""Vertical atmospheric interpolation with explicit out-of-range fallback."""
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple
import math
import numpy as np
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile


@dataclass
class InterpolatedAtmospherePoint:
    altitude_m: float
    temperature_k: float
    pressure_pa: float
    density_kg_m3: float
    wind_u_m_s: float
    wind_v_m_s: float
    wind_w_m_s: float
    used_fallback: bool
    quality_flag: str


def _interp_optional_series(
    alt_m: float,
    alts: List[float],
    vals: List[Optional[float]],
    log_scale: bool = False,
) -> Optional[float]:
    valid_pairs = [(a, v) for a, v in zip(alts, vals) if v is not None]
    if not valid_pairs:
        return None
    xs = np.array([p[0] for p in valid_pairs], dtype=np.float64)
    ys = np.array([p[1] for p in valid_pairs], dtype=np.float64)
    if alt_m < xs[0] or alt_m > xs[-1]:
        return None
    if log_scale and np.all(ys > 0.0):
        return float(math.exp(float(np.interp(alt_m, xs, np.log(ys)))))
    return float(np.interp(alt_m, xs, ys))


def interpolate_profile_at_altitude(
    profile: AtmosphericProfile,
    altitude_m: float,
    fallback_fn: Callable[[float], Tuple[float, float, float, float]],
) -> InterpolatedAtmospherePoint:
    """Interpolate T, P (log-linear), rho (log-linear), and wind (U, V, W) at geometric altitude.

    Outside the observed/profile altitude range or when a required thermodynamic field is missing,
    explicitly falls back to `fallback_fn(altitude_m)` (US Standard Atmosphere 1976) rather than
    extrapolating arbitrarily.
    """
    t_fb, p_fb, rho_fb, _ = fallback_fn(altitude_m)
    levels: List[AtmosphericLevel] = profile.levels
    if not levels:
        return InterpolatedAtmospherePoint(
            altitude_m=altitude_m,
            temperature_k=t_fb,
            pressure_pa=p_fb,
            density_kg_m3=rho_fb,
            wind_u_m_s=0.0,
            wind_v_m_s=0.0,
            wind_w_m_s=0.0,
            used_fallback=True,
            quality_flag="OUT_OF_RANGE_US76_FALLBACK",
        )

    alts = [lvl.altitude_m for lvl in levels]
    in_bounds = alts[0] <= altitude_m <= alts[-1]

    if not in_bounds:
        return InterpolatedAtmospherePoint(
            altitude_m=altitude_m,
            temperature_k=t_fb,
            pressure_pa=p_fb,
            density_kg_m3=rho_fb,
            wind_u_m_s=0.0,
            wind_v_m_s=0.0,
            wind_w_m_s=0.0,
            used_fallback=True,
            quality_flag="OUT_OF_RANGE_US76_FALLBACK",
        )

    t_val = _interp_optional_series(altitude_m, alts, [lvl.temperature_k for lvl in levels])
    p_val = _interp_optional_series(altitude_m, alts, [lvl.pressure_pa for lvl in levels], log_scale=True)
    rho_val = _interp_optional_series(altitude_m, alts, [lvl.density_kg_m3 for lvl in levels], log_scale=True)
    u_val = _interp_optional_series(altitude_m, alts, [lvl.wind_u_m_s for lvl in levels])
    v_val = _interp_optional_series(altitude_m, alts, [lvl.wind_v_m_s for lvl in levels])
    w_val = _interp_optional_series(altitude_m, alts, [lvl.wind_w_m_s for lvl in levels])

    used_fallback = any(x is None for x in (t_val, p_val, rho_val))
    return InterpolatedAtmospherePoint(
        altitude_m=altitude_m,
        temperature_k=t_val if t_val is not None else t_fb,
        pressure_pa=p_val if p_val is not None else p_fb,
        density_kg_m3=rho_val if rho_val is not None else rho_fb,
        wind_u_m_s=u_val if u_val is not None else 0.0,
        wind_v_m_s=v_val if v_val is not None else 0.0,
        wind_w_m_s=w_val if w_val is not None else 0.0,
        used_fallback=used_fallback,
        quality_flag="PARTIAL_US76_FALLBACK" if used_fallback else "PROFILE_INTERPOLATED",
    )
