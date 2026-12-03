# VYOMASTRA — Phase 4: Coordinate Reference Frames & Conventions

## 1. Supported Coordinate Frames
1. **ECI (Earth-Centred Inertial)**: Right-handed inertial frame centered at Earth's center of mass; $+Z_{\text{ECI}}$ along Earth's spin axis.
2. **ECEF (Earth-Centred Earth-Fixed)**: WGS84 rotating frame ($a = 6378137.0\text{ m}$, $f = 1/298.257223563$).
3. **Local ENU (East-North-Up)**: Right-handed local tangent plane at launch geodetic coordinates $(\phi, \lambda, h)$.
4. **Vehicle Body Frame**: Right-handed frame fixed to the vehicle; $+X_b$ points along the longitudinal nose/thrust axis, $+Y_b$ right, $+Z_b$ completing the right-handed triad.

## 2. Epoch & Earth Rotation Assumption
- At simulation time $t = 0\text{ s}$, ECI and ECEF frames are aligned ($\theta_{\text{GMST}} = 0\text{ rad}$).
- For $t > 0$, Earth rotates about $+Z_{\text{ECI}}$ at $\omega_\oplus = 7.2921159 \times 10^{-5}\text{ rad/s}$.
- Precession, nutation, and polar motion are neglected in this Phase 4 educational model.

## 3. Quaternion Convention
- **Ordering**: Scalar-first $[q_w, q_x, q_y, q_z]$.
- **Direction**: Body-to-ECI ($R_{IB}$), so $v_{\text{ECI}} = R_{IB} v_{\text{body}}$.
- **Normalization**: Unit norm enforced analytically and via Baumgarte-style derivative stabilization.
