"""Temporal interpolation between two bracketing atmospheric profiles."""
from datetime import datetime
from typing import Optional
from ..schemas.atmospheric_profile import AtmosphericLevel, AtmosphericProfile


def interpolate_profiles_temporally(
    p1: AtmosphericProfile,
    p2: AtmosphericProfile,
    target_iso_utc: str,
) -> Optional[AtmosphericProfile]:
    """Linearly interpolate between two profiles when target timestamp lies within [t1, t2]."""
    t1 = datetime.fromisoformat(p1.metadata.timestamp_utc.replace("Z", "+00:00")).timestamp()
    t2 = datetime.fromisoformat(p2.metadata.timestamp_utc.replace("Z", "+00:00")).timestamp()
    tt = datetime.fromisoformat(target_iso_utc.replace("Z", "+00:00")).timestamp()
    if t2 <= t1 or tt < t1 or tt > t2:
        return None
    w = (tt - t1) / (t2 - t1)

    def blend(a: Optional[float], b: Optional[float]) -> Optional[float]:
        if a is None or b is None:
            return None
        return (1.0 - w) * a + w * b

    n = min(len(p1.levels), len(p2.levels))
    levels = [
        AtmosphericLevel(
            altitude_m=p1.levels[i].altitude_m,
            temperature_k=blend(p1.levels[i].temperature_k, p2.levels[i].temperature_k),
            pressure_pa=blend(p1.levels[i].pressure_pa, p2.levels[i].pressure_pa),
            density_kg_m3=blend(p1.levels[i].density_kg_m3, p2.levels[i].density_kg_m3),
            wind_u_m_s=blend(p1.levels[i].wind_u_m_s, p2.levels[i].wind_u_m_s),
            wind_v_m_s=blend(p1.levels[i].wind_v_m_s, p2.levels[i].wind_v_m_s),
            wind_w_m_s=blend(p1.levels[i].wind_w_m_s, p2.levels[i].wind_w_m_s),
            quality_flag="TEMPORALLY_INTERPOLATED",
        )
        for i in range(n)
    ]
    meta = p1.metadata.model_copy(update={"timestamp_utc": target_iso_utc})
    return AtmosphericProfile(
        profile_id=f"{p1.profile_id}_interp",
        metadata=meta,
        levels=levels,
        min_altitude_m=min(lvl.altitude_m for lvl in levels) if levels else 0.0,
        max_altitude_m=max(lvl.altitude_m for lvl in levels) if levels else 0.0,
    )
