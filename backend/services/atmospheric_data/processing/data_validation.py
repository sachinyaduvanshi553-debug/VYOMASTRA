"""Validation, physical bounds checking, sorting, and deduplication of atmospheric levels."""
from typing import List, Tuple
import math
from ..schemas.atmospheric_profile import AtmosphericLevel


def is_valid_number(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def validate_and_clean_levels(levels: List[AtmosphericLevel]) -> Tuple[List[AtmosphericLevel], List[str]]:
    """Validate physical ranges, sort ascending by altitude, and merge duplicate altitudes."""
    warnings: List[str] = []
    cleaned: List[AtmosphericLevel] = []

    for lvl in levels:
        if not is_valid_number(lvl.altitude_m) or lvl.altitude_m < -500.0 or lvl.altitude_m > 200000.0:
            warnings.append(f"Rejected out-of-bounds altitude level: {lvl.altitude_m} m")
            continue

        temp = lvl.temperature_k
        if temp is not None and (not is_valid_number(temp) or temp < 100.0 or temp > 400.0):
            warnings.append(f"Invalid temperature {temp} K at {lvl.altitude_m} m set to missing.")
            temp = None

        pres = lvl.pressure_pa
        if pres is not None and (not is_valid_number(pres) or pres < 0.0 or pres > 120000.0):
            warnings.append(f"Invalid pressure {pres} Pa at {lvl.altitude_m} m set to missing.")
            pres = None

        rho = lvl.density_kg_m3
        if rho is not None and (not is_valid_number(rho) or rho < 0.0 or rho > 2.5):
            warnings.append(f"Invalid density {rho} kg/m^3 at {lvl.altitude_m} m set to missing.")
            rho = None

        rh = lvl.relative_humidity_pct
        if rh is not None and (not is_valid_number(rh) or rh < 0.0 or rh > 100.0):
            warnings.append(f"Invalid RH {rh}% at {lvl.altitude_m} m set to missing.")
            rh = None

        cleaned.append(
            AtmosphericLevel(
                altitude_m=lvl.altitude_m,
                geopotential_altitude_m=lvl.geopotential_altitude_m,
                temperature_k=temp,
                pressure_pa=pres,
                density_kg_m3=rho,
                relative_humidity_pct=rh,
                wind_u_m_s=lvl.wind_u_m_s if is_valid_number(lvl.wind_u_m_s) else None,
                wind_v_m_s=lvl.wind_v_m_s if is_valid_number(lvl.wind_v_m_s) else None,
                wind_w_m_s=lvl.wind_w_m_s if is_valid_number(lvl.wind_w_m_s) else None,
                quality_flag=lvl.quality_flag,
            )
        )

    # Sort ascending by geometric altitude
    cleaned.sort(key=lambda x: x.altitude_m)

    # Deduplicate exact/near-duplicate altitudes (< 0.5 m apart), keeping most complete record
    deduped: List[AtmosphericLevel] = []
    for lvl in cleaned:
        if deduped and abs(lvl.altitude_m - deduped[-1].altitude_m) < 0.5:
            prev = deduped[-1]
            warnings.append(f"Merged duplicate altitude level at ~{lvl.altitude_m:.1f} m.")
            deduped[-1] = AtmosphericLevel(
                altitude_m=prev.altitude_m,
                geopotential_altitude_m=prev.geopotential_altitude_m or lvl.geopotential_altitude_m,
                temperature_k=prev.temperature_k if prev.temperature_k is not None else lvl.temperature_k,
                pressure_pa=prev.pressure_pa if prev.pressure_pa is not None else lvl.pressure_pa,
                density_kg_m3=prev.density_kg_m3 if prev.density_kg_m3 is not None else lvl.density_kg_m3,
                relative_humidity_pct=(
                    prev.relative_humidity_pct
                    if prev.relative_humidity_pct is not None
                    else lvl.relative_humidity_pct
                ),
                wind_u_m_s=prev.wind_u_m_s if prev.wind_u_m_s is not None else lvl.wind_u_m_s,
                wind_v_m_s=prev.wind_v_m_s if prev.wind_v_m_s is not None else lvl.wind_v_m_s,
                wind_w_m_s=prev.wind_w_m_s if prev.wind_w_m_s is not None else lvl.wind_w_m_s,
                quality_flag=prev.quality_flag,
            )
        else:
            deduped.append(lvl)

    return deduped, warnings
