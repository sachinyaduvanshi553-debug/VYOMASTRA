/**
 * Pure TypeScript ECI -> ECEF & Quaternion Attitude Synchronization Utilities.
 *
 * Conventions matching backend/services/physics_engine/core/transformations.py:
 * - ECI & ECEF coincide at t_s = 0.0 s.
 * - Earth rotates around +Z_ECI at OMEGA_EARTH = 7.2921159e-5 rad/s.
 * - Backend quaternion q_body_to_eci = [qw, qx, qy, qz] (scalar-first) transforms Body -> ECI.
 * - Cesium.Quaternion(x, y, z, w) is scalar-last, transforming Body -> ECEF for Cesium Entity.
 */

export const OMEGA_EARTH_RAD_S = 7.2921159e-5;

export interface QuatScalarFirst {
  w: number;
  x: number;
  y: number;
  z: number;
}

export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export function normalizeQuat(q: QuatScalarFirst): QuatScalarFirst {
  const n = Math.hypot(q.w, q.x, q.y, q.z);
  if (n < 1e-12) return { w: 1, x: 0, y: 0, z: 0 };
  return { w: q.w / n, x: q.x / n, y: q.y / n, z: q.z / n };
}

/** Hamilton product a * b for scalar-first quaternions. */
export function multiplyQuat(a: QuatScalarFirst, b: QuatScalarFirst): QuatScalarFirst {
  return {
    w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
    x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
    y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
    z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
  };
}

/** Spherical linear interpolation (SLERP) taking shortest arc. */
export function slerpQuat(q1: QuatScalarFirst, q2: QuatScalarFirst, alpha: number): QuatScalarFirst {
  const a = normalizeQuat(q1);
  let b = normalizeQuat(q2);
  let dot = a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z;
  if (dot < 0) {
    b = { w: -b.w, x: -b.x, y: -b.y, z: -b.z };
    dot = -dot;
  }
  const t = Math.max(0, Math.min(1, alpha));
  if (dot > 0.9995) {
    return normalizeQuat({
      w: a.w + t * (b.w - a.w),
      x: a.x + t * (b.x - a.x),
      y: a.y + t * (b.y - a.y),
      z: a.z + t * (b.z - a.z),
    });
  }
  const theta0 = Math.acos(Math.min(1, Math.max(-1, dot)));
  const sinTheta0 = Math.sin(theta0);
  const w1 = Math.sin((1 - t) * theta0) / sinTheta0;
  const w2 = Math.sin(t * theta0) / sinTheta0;
  return normalizeQuat({
    w: w1 * a.w + w2 * b.w,
    x: w1 * a.x + w2 * b.x,
    y: w1 * a.y + w2 * b.y,
    z: w1 * a.z + w2 * b.z,
  });
}

/** Transform ECI vector to ECEF at simulation time t_s [s] (rotation around Z by -omega_earth * t_s). */
export function eciToEcefVec3(rEci: Vec3, tS: number): Vec3 {
  const theta = OMEGA_EARTH_RAD_S * tS;
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  return {
    x: c * rEci.x + s * rEci.y,
    y: -s * rEci.x + c * rEci.y,
    z: rEci.z,
  };
}

/** Convert Body-to-ECI quaternion [qw, qx, qy, qz] to Body-to-ECEF quaternion at t_s [s]. */
export function bodyToEciQuatToBodyToEcef(
  qBodyToEciArr: number[],
  tS: number
): QuatScalarFirst {
  const qBI = normalizeQuat({
    w: qBodyToEciArr[0] ?? 1,
    x: qBodyToEciArr[1] ?? 0,
    y: qBodyToEciArr[2] ?? 0,
    z: qBodyToEciArr[3] ?? 0,
  });
  const halfTheta = 0.5 * OMEGA_EARTH_RAD_S * tS;
  // q_eci_to_ecef rotates around +Z by -theta => [cos(theta/2), 0, 0, -sin(theta/2)]
  const qEciToEcef: QuatScalarFirst = {
    w: Math.cos(halfTheta),
    x: 0,
    y: 0,
    z: -Math.sin(halfTheta),
  };
  return normalizeQuat(multiplyQuat(qEciToEcef, qBI));
}

/** Rotate a 3D vector by a scalar-first unit quaternion q * v * q^-1. */
export function rotateVecByQuat(q: QuatScalarFirst, v: Vec3): Vec3 {
  const u = normalizeQuat(q);
  const qv: QuatScalarFirst = { w: 0, x: v.x, y: v.y, z: v.z };
  const qConj: QuatScalarFirst = { w: u.w, x: -u.x, y: -u.y, z: -u.z };
  const res = multiplyQuat(multiplyQuat(u, qv), qConj);
  return { x: res.x, y: res.y, z: res.z };
}

/** Linearly interpolate two 3D vectors. */
export function lerpVec3(a: Vec3, b: Vec3, alpha: number): Vec3 {
  const t = Math.max(0, Math.min(1, alpha));
  return {
    x: a.x + t * (b.x - a.x),
    y: a.y + t * (b.y - a.y),
    z: a.z + t * (b.z - a.z),
  };
}
