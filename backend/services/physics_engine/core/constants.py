"""Physical, planetary, and mathematical constants (SI units)."""

# Earth WGS84 & Gravity
WGS84_A_M = 6378137.0  # Semi-major axis [m]
WGS84_F = 1.0 / 298.257223563  # Flattening [-]
WGS84_E2 = WGS84_F * (2.0 - WGS84_F)  # First eccentricity squared [-]
OMEGA_EARTH_RAD_S = 7.2921159e-5  # Sidereal rotation rate [rad/s]
MU_EARTH_M3_S2 = 3.986004418e14  # Gravitational parameter [m^3/s^2]
J2_EARTH = 1.08262668e-3  # Zonal harmonic J2 [-]
R_EARTH_MEAN_M = 6356766.0  # Mean radius for geopotential altitude [m]

# Standard Gravity & Atmosphere
G0_M_S2 = 9.80665  # Standard gravity [m/s^2]
P_SEA_LEVEL_PA = 101325.0  # Standard sea-level pressure [Pa]
R_AIR_J_KG_K = 287.05287  # Specific gas constant for dry air [J/(kg*K)]
GAMMA_AIR = 1.4  # Ratio of specific heats [-]
