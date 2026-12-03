# VYOMASTRA — Phase 6: Coordinate Transformations

## Transformation Pipeline
```
Backend ECI State (r_eci, q_body_to_eci, t_s)
   │
   ▼  R_z(-omega_earth * t_s)
ECEF Cartesian Position (r_ecef)
   │
   ▼  q_body_to_ecef = q_eci_to_ecef(t_s) * q_body_to_eci
Cesium Entity Position & Scalar-Last Quaternion (qx, qy, qz, qw)
```

## Conventions
- **ECI & ECEF Epoch**: Aligned at `t_s = 0.0 s`; Earth rotates about `+Z_ECI` at `OMEGA_EARTH_RAD_S = 7.2921159e-5 rad/s`.
- **Body Frame**: `+X_b` along nose (thrust axis), `+Y_b` right, `+Z_b` down-right-hand.
- **glTF Model Axes**: `rocket.glb` nose points along `+X` in glTF (`+Y` up), which Cesium's `Y_UP_TO_Z_UP` loader preserves as `+X` forward in Entity local space.
