"""Spatial distance and inverse-distance-weighted scalar helpers."""
import math
from typing import List, Tuple


def haversine_distance_km(lat1_deg: float, lon1_deg: float, lat2_deg: float, lon2_deg: float) -> float:
    """Compute great-circle distance [km] between two WGS84 lat/lon coordinates."""
    r_km = 6371.0088
    p1, p2 = math.radians(lat1_deg), math.radians(lat2_deg)
    dp = math.radians(lat2_deg - lat1_deg)
    dl = math.radians(lon2_deg - lon1_deg)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r_km * math.asin(min(1.0, math.sqrt(a)))


def idw_interpolate(points: List[Tuple[float, float, float]], target_lat: float, target_lon: float) -> float:
    """Inverse-distance-weighted interpolation from (lat, lon, value) grid points."""
    if not points:
        raise ValueError("No spatial grid points supplied.")
    weights = []
    values = []
    for lat, lon, val in points:
        d = haversine_distance_km(lat, lon, target_lat, target_lon)
        if d < 1e-6:
            return val
        weights.append(1.0 / (d * d))
        values.append(val)
    total_w = sum(weights)
    return sum(w * v for w, v in zip(weights, values)) / total_w
