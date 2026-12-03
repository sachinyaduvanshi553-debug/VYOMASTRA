"""Reference frame definitions and validation helpers."""
from enum import Enum


class ReferenceFrame(str, Enum):
    """Explicitly supported coordinate reference frames."""

    ECI = "ECI"  # Earth-Centred Inertial (J2000-aligned, coincides with ECEF at t=0)
    ECEF = "ECEF"  # Earth-Centred Earth-Fixed (WGS84 rotating with OMEGA_EARTH)
    ENU = "ENU"  # Local East-North-Up tangent frame
    BODY = "BODY"  # Vehicle Body Frame (+X_b nose, +Y_b right, +Z_b down-right-hand)
