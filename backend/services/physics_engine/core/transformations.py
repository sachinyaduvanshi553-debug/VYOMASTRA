"""Coordinate frame transformations and quaternion kinematics (SI units).

Epoch Assumption:
- At t_s = 0.0, ECI and ECEF frames are aligned (GMST = 0 rad).
- For t_s > 0, Earth rotates around +Z_ECI at OMEGA_EARTH_RAD_S.
- Simplified rotation neglects precession, nutation, and polar motion.
"""
from typing import Tuple
import numpy as np
from .constants import OMEGA_EARTH_RAD_S, WGS84_A_M, WGS84_E2, WGS84_F


def geodetic_to_ecef(lat_deg: float, lon_deg: float, alt_m: float) -> np.ndarray:
    """Convert WGS84 geodetic (deg, deg, m) to ECEF position [m]."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    sin_lat, cos_lat = np.sin(lat), np.cos(lat)
    n_val = WGS84_A_M / np.sqrt(1.0 - WGS84_E2 * sin_lat * sin_lat)
    return np.array(
        [
            (n_val + alt_m) * cos_lat * np.cos(lon),
            (n_val + alt_m) * cos_lat * np.sin(lon),
            (n_val * (1.0 - WGS84_E2) + alt_m) * sin_lat,
        ],
        dtype=np.float64,
    )


def ecef_to_geodetic(r_ecef: np.ndarray) -> Tuple[float, float, float]:
    """Convert ECEF position [m] to WGS84 geodetic (lat_deg, lon_deg, alt_m)."""
    x, y, z = float(r_ecef[0]), float(r_ecef[1]), float(r_ecef[2])
    lon = np.arctan2(y, x)
    p = np.hypot(x, y)
    b = WGS84_A_M * (1.0 - WGS84_F)
    ep2 = (WGS84_A_M**2 - b**2) / (b**2)

    if p < 1e-9:
        lat = np.sign(z) * (np.pi / 2.0)
        alt = abs(z) - b
        return float(np.rad2deg(lat)), float(np.rad2deg(lon)), float(alt)

    theta = np.arctan2(z * WGS84_A_M, p * b)
    sin_t, cos_t = np.sin(theta), np.cos(theta)
    lat = np.arctan2(z + ep2 * b * sin_t**3, p - WGS84_E2 * WGS84_A_M * cos_t**3)
    sin_lat = np.sin(lat)
    n_val = WGS84_A_M / np.sqrt(1.0 - WGS84_E2 * sin_lat * sin_lat)
    alt = p / np.cos(lat) - n_val
    return float(np.rad2deg(lat)), float(np.rad2deg(lon)), float(alt)


def ecef_to_eci(vec_ecef: np.ndarray, t_s: float) -> np.ndarray:
    """Rotate vector from ECEF to ECI at simulation time t_s [s]."""
    theta = OMEGA_EARTH_RAD_S * t_s
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64) @ vec_ecef


def eci_to_ecef(vec_eci: np.ndarray, t_s: float) -> np.ndarray:
    """Rotate vector from ECI to ECEF at simulation time t_s [s]."""
    theta = OMEGA_EARTH_RAD_S * t_s
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64) @ vec_eci


def enu_to_ecef_matrix(lat_deg: float, lon_deg: float) -> np.ndarray:
    """Return 3x3 rotation matrix transforming local ENU vectors to ECEF."""
    lat, lon = np.deg2rad(lat_deg), np.deg2rad(lon_deg)
    slat, clat = np.sin(lat), np.cos(lat)
    slon, clon = np.sin(lon), np.cos(lon)
    east = np.array([-slon, clon, 0.0], dtype=np.float64)
    north = np.array([-slat * clon, -slat * slon, clat], dtype=np.float64)
    up = np.array([clat * clon, clat * slon, slat], dtype=np.float64)
    return np.column_stack((east, north, up))


def quat_normalize(q: np.ndarray) -> np.ndarray:
    """Normalize quaternion [qw, qx, qy, qz] to unit norm."""
    norm = float(np.linalg.norm(q))
    if norm < 1e-12:
        return np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)
    return q / norm


def quat_to_rot_matrix(q: np.ndarray) -> np.ndarray:
    """Convert unit quaternion [qw, qx, qy, qz] to 3x3 Body-to-ECI matrix R_IB."""
    qw, qx, qy, qz = quat_normalize(q)
    return np.array(
        [
            [1.0 - 2.0 * (qy * qy + qz * qz), 2.0 * (qx * qy - qz * qw), 2.0 * (qx * qz + qy * qw)],
            [2.0 * (qx * qy + qz * qw), 1.0 - 2.0 * (qx * qx + qz * qz), 2.0 * (qy * qz - qx * qw)],
            [2.0 * (qx * qz - qy * qw), 2.0 * (qy * qz + qx * qw), 1.0 - 2.0 * (qx * qx + qy * qy)],
        ],
        dtype=np.float64,
    )


def rot_matrix_to_quat(r_mat: np.ndarray) -> np.ndarray:
    """Convert 3x3 proper orthogonal matrix to unit quaternion [qw, qx, qy, qz]."""
    tr = float(np.trace(r_mat))
    if tr > 0.0:
        s = 2.0 * np.sqrt(tr + 1.0)
        qw = 0.25 * s
        qx = (r_mat[2, 1] - r_mat[1, 2]) / s
        qy = (r_mat[0, 2] - r_mat[2, 0]) / s
        qz = (r_mat[1, 0] - r_mat[0, 1]) / s
    elif r_mat[0, 0] > r_mat[1, 1] and r_mat[0, 0] > r_mat[2, 2]:
        s = 2.0 * np.sqrt(1.0 + r_mat[0, 0] - r_mat[1, 1] - r_mat[2, 2])
        qw = (r_mat[2, 1] - r_mat[1, 2]) / s
        qx = 0.25 * s
        qy = (r_mat[0, 1] + r_mat[1, 0]) / s
        qz = (r_mat[0, 2] + r_mat[2, 0]) / s
    elif r_mat[1, 1] > r_mat[2, 2]:
        s = 2.0 * np.sqrt(1.0 + r_mat[1, 1] - r_mat[0, 0] - r_mat[2, 2])
        qw = (r_mat[0, 2] - r_mat[2, 0]) / s
        qx = (r_mat[0, 1] + r_mat[1, 0]) / s
        qy = 0.25 * s
        qz = (r_mat[1, 2] + r_mat[2, 1]) / s
    else:
        s = 2.0 * np.sqrt(1.0 + r_mat[2, 2] - r_mat[0, 0] - r_mat[1, 1])
        qw = (r_mat[1, 0] - r_mat[0, 1]) / s
        qx = (r_mat[0, 2] + r_mat[2, 0]) / s
        qy = (r_mat[1, 2] + r_mat[2, 1]) / s
        qz = 0.25 * s
    return quat_normalize(np.array([qw, qx, qy, qz], dtype=np.float64))


def quat_derivative(q: np.ndarray, omega_body: np.ndarray) -> np.ndarray:
    """Compute dq/dt = 0.5 * Omega(omega_body) @ q."""
    qw, qx, qy, qz = q
    p, q_rate, r = omega_body
    return 0.5 * np.array(
        [
            -qx * p - qy * q_rate - qz * r,
            qw * p + qy * r - qz * q_rate,
            qw * q_rate - qx * r + qz * p,
            qw * r + qx * q_rate - qy * p,
        ],
        dtype=np.float64,
    )


def quat_to_euler_zyx(q: np.ndarray) -> Tuple[float, float, float]:
    """Return (roll_deg, pitch_deg, yaw_deg) from unit quaternion [qw, qx, qy, qz]."""
    qw, qx, qy, qz = quat_normalize(q)
    roll = np.arctan2(2.0 * (qw * qx + qy * qz), 1.0 - 2.0 * (qx * qx + qy * qy))
    pitch = np.arcsin(np.clip(2.0 * (qw * qy - qz * qx), -1.0, 1.0))
    yaw = np.arctan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))
    return float(np.rad2deg(roll)), float(np.rad2deg(pitch)), float(np.rad2deg(yaw))


def launch_attitude_quaternion(
    lat_deg: float,
    lon_deg: float,
    azimuth_deg: float,
    elevation_deg: float = 87.0,
    t_s: float = 0.0,
) -> np.ndarray:
    """Construct initial Body-to-ECI quaternion aligned with launch azimuth and elevation."""
    az, el = np.deg2rad(azimuth_deg), np.deg2rad(elevation_deg)
    x_enu = np.array([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], dtype=np.float64)
    x_enu /= np.linalg.norm(x_enu)

    ref_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    if abs(np.dot(x_enu, ref_up)) > 0.999:
        ref_up = np.array([np.sin(az + np.pi / 2.0), np.cos(az + np.pi / 2.0), 0.0], dtype=np.float64)
    y_enu = np.cross(x_enu, ref_up)
    y_enu /= np.linalg.norm(y_enu)
    z_enu = np.cross(x_enu, y_enu)

    r_body_to_enu = np.column_stack((x_enu, y_enu, z_enu))
    r_enu_to_ecef = enu_to_ecef_matrix(lat_deg, lon_deg)
    theta = OMEGA_EARTH_RAD_S * t_s
    c, s = np.cos(theta), np.sin(theta)
    r_ecef_to_eci = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    return rot_matrix_to_quat(r_ecef_to_eci @ r_enu_to_ecef @ r_body_to_enu)
