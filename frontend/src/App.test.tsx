import { describe, it, expect } from "vitest";
import type { CameraPreset } from "./types/vyomastra";

describe("VYOMASTRA Frontend Smoke Tests", () => {
  it("defines valid camera presets", () => {
    const presets: CameraPreset[] = [
      "GLOBAL",
      "LAUNCH_SITE",
      "ROCKET_CHASE",
      "SIDE_VIEW",
      "ORBITAL",
      "FREE_CAMERA",
    ];
    expect(presets).toHaveLength(6);
  });
});
