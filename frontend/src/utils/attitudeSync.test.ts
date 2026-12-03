import { describe, it, expect } from "vitest";
import fs from "node:fs";
import path from "node:path";
import {
  bodyToEciQuatToBodyToEcef,
  eciToEcefVec3,
  lerpVec3,
  normalizeQuat,
  OMEGA_EARTH_RAD_S,
  rotateVecByQuat,
  slerpQuat,
} from "./attitudeSync";

describe("Phase 6: 3D Rocket Model & Attitude Synchronization", () => {
  it("verifies rocket.glb exists with valid glTF 2.0 binary magic header", () => {
    const glbPath = path.resolve(__dirname, "../../public/models/rocket/rocket.glb");
    expect(fs.existsSync(glbPath)).toBe(true);
    const buf = fs.readFileSync(glbPath);
    expect(buf.readUInt32LE(0)).toBe(0x46546c67); // "glTF"
    expect(buf.readUInt32LE(4)).toBe(2); // version 2
  });

  it("handles identity orientation and 90/180-degree principal-axis rotations", () => {
    const forward = { x: 1, y: 0, z: 0 };

    // 1. Identity
    const qId = bodyToEciQuatToBodyToEcef([1, 0, 0, 0], 0);
    const vId = rotateVecByQuat(qId, forward);
    expect(vId.x).toBeCloseTo(1, 6);
    expect(vId.y).toBeCloseTo(0, 6);
    expect(vId.z).toBeCloseTo(0, 6);

    // 2. 90 deg about +Z => +X rotates to +Y
    const s45 = Math.SQRT1_2;
    const vZ90 = rotateVecByQuat(bodyToEciQuatToBodyToEcef([s45, 0, 0, s45], 0), forward);
    expect(vZ90.x).toBeCloseTo(0, 6);
    expect(vZ90.y).toBeCloseTo(1, 6);
    expect(vZ90.z).toBeCloseTo(0, 6);

    // 3. 90 deg about +Y => +X rotates to -Z
    const vY90 = rotateVecByQuat(bodyToEciQuatToBodyToEcef([s45, 0, s45, 0], 0), forward);
    expect(vY90.x).toBeCloseTo(0, 6);
    expect(vY90.y).toBeCloseTo(0, 6);
    expect(vY90.z).toBeCloseTo(-1, 6);

    // 4. 180 deg about +Z => +X rotates to -X
    const vZ180 = rotateVecByQuat(bodyToEciQuatToBodyToEcef([0, 0, 0, 1], 0), forward);
    expect(vZ180.x).toBeCloseTo(-1, 6);
    expect(vZ180.y).toBeCloseTo(0, 6);

    // 5. 180 deg about +X => +X remains +X
    const vX180 = rotateVecByQuat(bodyToEciQuatToBodyToEcef([0, 1, 0, 0], 0), forward);
    expect(vX180.x).toBeCloseTo(1, 6);
  });

  it("keeps ECI->ECEF position and quaternion transformation consistent under Earth rotation", () => {
    const tS = 1000.0;
    const rEci = { x: 6400000, y: 1200000, z: 500000 };
    const rEcef = eciToEcefVec3(rEci, tS);

    // Magnitude preserved under pure rotation
    const magEci = Math.hypot(rEci.x, rEci.y, rEci.z);
    const magEcef = Math.hypot(rEcef.x, rEcef.y, rEcef.z);
    expect(magEcef).toBeCloseTo(magEci, 4);

    // Identity body-to-ECI rotated into ECEF matches eciToEcefVec3([1,0,0], tS)
    const qBodyToEcef = bodyToEciQuatToBodyToEcef([1, 0, 0, 0], tS);
    const noseEcef = rotateVecByQuat(qBodyToEcef, { x: 1, y: 0, z: 0 });
    expect(noseEcef.x).toBeCloseTo(Math.cos(OMEGA_EARTH_RAD_S * tS), 6);
    expect(noseEcef.y).toBeCloseTo(-Math.sin(OMEGA_EARTH_RAD_S * tS), 6);
    expect(noseEcef.z).toBeCloseTo(0, 6);
  });

  it("performs SLERP attitude interpolation and linear position interpolation smoothly", () => {
    const q0 = normalizeQuat({ w: 1, x: 0, y: 0, z: 0 });
    const s45 = Math.SQRT1_2;
    const q90 = normalizeQuat({ w: s45, x: 0, y: 0, z: s45 });
    const qMid = slerpQuat(q0, q90, 0.5);
    const vMid = rotateVecByQuat(qMid, { x: 1, y: 0, z: 0 });
    expect(vMid.x).toBeCloseTo(Math.cos(Math.PI / 4), 5);
    expect(vMid.y).toBeCloseTo(Math.sin(Math.PI / 4), 5);

    const pMid = lerpVec3({ x: 0, y: 100, z: 200 }, { x: 10, y: 200, z: 400 }, 0.5);
    expect(pMid).toEqual({ x: 5, y: 150, z: 300 });
  });
});
