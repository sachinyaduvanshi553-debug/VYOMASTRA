# VYOMASTRA — Phase 6: 3D Visualisation Architecture

## Overview
Phase 6 upgrades `frontend/src/components/EarthViewport.tsx` to render an original glTF 2.0 binary rocket (`frontend/public/models/rocket/rocket.glb`) synchronized to authoritative 6-DOF backend states.

## Components
- **3D Asset (`frontend/public/models/rocket/rocket.glb`)**: Generated via `scripts/generate_rocket_glb.py` (16.5 m length, 1.2 m diameter, nose cone, main body, 4 aerodynamic fins, engine nozzle; geometric center origin; `+X` forward).
- **Attitude & Coordinate Utilities (`frontend/src/utils/attitudeSync.ts`)**: `eciToEcefVec3`, `bodyToEciQuatToBodyToEcef`, `slerpQuat`, `lerpVec3`, `rotateVecByQuat`.
- **Playback & Camera Controls (`EarthViewport.tsx`)**: Play/Pause/Restart, speeds `0.25x`–`10x`, timeline scrubber, clickable backend event markers, 6 camera modes (`GLOBAL`, `LAUNCH_SITE`, `ROCKET_CHASE`, `SIDE_VIEW`, `ORBITAL`, `FREE_CAMERA`), throttled telemetry overlay, and thrust-gated educational engine plume.
