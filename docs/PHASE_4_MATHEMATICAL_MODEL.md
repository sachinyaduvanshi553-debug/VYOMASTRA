# VYOMASTRA — Phase 4: Mathematical Model (SI Units)

## 1. Rigid-Body State Vector
$$X = [r_{\text{ECI}}, v_{\text{ECI}}, q_{B\to I}, \omega_B]^T \in \mathbb{R}^{13}$$

- $r_{\text{ECI}} \in \mathbb{R}^3$: Inertial position [m]
- $v_{\text{ECI}} \in \mathbb{R}^3$: Inertial velocity [m/s]
- $q_{B\to I} = [q_w, q_x, q_y, q_z]^T$: Scalar-first unit quaternion rotating Body vectors into ECI ($v_{\text{ECI}} = R_{IB} v_{\text{body}}$)
- $\omega_B = [p, q, r]^T$: Body angular velocity [rad/s]

## 2. Translational Dynamics (ECI Frame)
$$\frac{dr}{dt} = v, \qquad m(t)\frac{dv}{dt} = F_{\text{gravity, ECI}} + R_{IB} F_{\text{propulsion, body}} + R_{IB} F_{\text{aero, body}}$$

## 3. Rotational Dynamics (Body Frame)
$$\dot{q} = \frac{1}{2}\Omega(\omega)q + k_{\text{norm}}(1 - \|q\|^2)q$$
$$I(t)\dot{\omega} + \omega \times (I(t)\omega) = M_{\text{aero, body}}$$

## 4. Force Models & Limitations
- **Gravity**: Central inverse-square + WGS84 $J_2$ zonal harmonic ($\mu = 3.986004418\times 10^{14}\text{ m}^3/\text{s}^2$, $J_2 = 1.08262668\times 10^{-3}$). Higher-order spherical harmonics ($J_3$, tesseral) are omitted.
- **Atmosphere**: US Standard Atmosphere 1976 up to $84.852\text{ km}$ geopotential altitude; simplified exponential scale-height decay ($H = 7000\text{ m}$) above $86\text{ km}$.
- **Aerodynamics**: Co-rotating atmosphere relative velocity $v_{\text{rel}} = v_{\text{ECI}} - \omega_\oplus \times r_{\text{ECI}}$; piecewise-linear $C_D(\text{Mach})$, normal force slope $C_{N\alpha}$, weathercock restoring moment, and rotational damping.
- **Mass/Inertia**: Axisymmetric cylindrical diagonal inertia approximation updated with stage propellant depletion.

## References
- NASA Systems Engineering Handbook: https://www.nasa.gov/reference/systems-engineering-handbook/
- SciPy `solve_ivp`: https://docs.scipy.org/doc/scipy/reference/integrate.html
- RocketPy Reference Documentation: https://docs.rocketpy.org/en/latest/
