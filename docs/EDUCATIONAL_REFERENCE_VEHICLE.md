# VYOMASTRA — Educational Reference Vehicle (`VYM-EDU-1`)

## Provenance & Non-Flight-Use Designation
- `parameter_source = "SYNTHETIC_EDUCATIONAL_MODEL"`
- `operational_vehicle = False`
- `flight_certified = False`

`VYM-EDU-1` is an internally consistent, non-proprietary 2-stage synthetic educational launch vehicle created solely to verify the 6-DOF physics engine, coordinate transformations, and end-to-end API/UI integration. Real-world presets (`PSLV`, `LVM3`, `Falcon 9 Block 5`, `Electron`) remain explicitly marked incomplete (`is_complete_6dof_model = False`) and are rejected with HTTP `422` if submitted for full 6-DOF execution.

## Stage Parameters
| Parameter | Stage 1 (Edu Booster) | Stage 2 (Edu Sustainer) |
| :--- | :--- | :--- |
| Dry Mass | 1,350 kg | 500 kg |
| Propellant Mass | 11,200 kg | 3,000 kg |
| Vacuum Thrust | 285.0 kN | 62.0 kN |
| Sea-Level Thrust | 252.0 kN | 45.0 kN |
| Vacuum $I_{sp}$ | 310 s | 335 s |
| Sea-Level $I_{sp}$ | 275 s | 245 s |
| Burn Duration | 115 s | 140 s |
| Diameter / Length | 1.2 m / 10.5 m | 1.2 m / 6.0 m |

## Assumptions & Limitations
1. Axisymmetric cylindrical diagonal inertia tensor (`compute_cylinder_inertia_tensor`).
2. Constant propellant mass flow rate during each stage burn.
3. Illustrative piecewise-linear $C_D(\text{Mach})$ curve ($0.28$ subsonic, $0.58$ transonic peak, $0.34$ supersonic), not wind-tunnel calibrated.
4. Instantaneous stage separation at Stage 1 burnout without interstage dynamics.
