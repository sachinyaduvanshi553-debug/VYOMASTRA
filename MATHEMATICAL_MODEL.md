# VYOMASTRA — Mathematical Model Specification (Phase 3 Target)

> **Note:** The 6-DOF physics engine is scheduled for **Phase 3** and is not yet implemented in code. This document defines the mathematical formulation to be implemented and validated.

## 1. Rigid-Body State Vector
$$X = [r, v, q, \omega]^T$$
- $r \in \mathbb{R}^3$: Position vector in ECI frame (m)
- $v \in \mathbb{R}^3$: Linear velocity vector in ECI frame (m/s)
- $q = [q_w, q_x, q_y, q_z]^T$: Unit attitude quaternion (Body relative to ECI)
- $\omega = [p, q, r]^T$: Angular velocity vector in Vehicle Body frame (rad/s)

## 2. Coordinate Frames
- **ECI (Earth-Centered Inertial, J2000)**: Origin at Earth's center of mass; non-rotating.
- **ECEF (Earth-Centered Earth-Fixed, WGS84)**: Rotates with Earth ($\omega_\oplus = 7.2921159 \times 10^{-5}\text{ rad/s}$).
- **Local ENU (East-North-Up)**: Tangent to launch site geodetic coordinates.
- **Vehicle Body Frame**: $X_b$ along longitudinal axis (nose), $Y_b$ right, $Z_b$ completing right-handed triad.

## 3. Governing Equations
- **Translation**: $\dot{r} = v$, $\dot{v} = \frac{1}{m(t)} (F_{\text{thrust}} + F_{\text{aero}} + F_{\text{gravity}})$
- **Quaternion Kinematics**: $\dot{q} = \frac{1}{2} \Omega(\omega) q$
- **Rotation (Euler's Equation)**: $I(t)\dot{\omega} + \omega \times (I(t)\omega) = M_{\text{aero}} + M_{\text{thrust}} - \dot{I}(t)\omega$
