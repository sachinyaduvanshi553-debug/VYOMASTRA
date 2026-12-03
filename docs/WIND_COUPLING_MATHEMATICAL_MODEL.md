# VYOMASTRA — Wind Coupling Mathematical Model

## Frame Transformation (Local ENU → ECEF → ECI)
Atmospheric providers supply wind in the local Earth-relative **ENU** frame:
$$w_{\text{ENU}} = [u_{\text{East}}, v_{\text{North}}, w_{\text{Up}}]^T$$

At geodetic coordinates $(\phi, \lambda)$ and simulation time $t_s$:
$$w_{\text{ECEF}} = R_{\text{ENU}\to\text{ECEF}}(\phi, \lambda)\, w_{\text{ENU}}, \qquad w_{\text{ECI}} = R_{\text{ECEF}\to\text{ECI}}(t_s)\, w_{\text{ECEF}}$$

## Relative Air Velocity (No Double-Counting Earth Rotation)
In the ECI inertial frame, the co-rotating background atmosphere moves at $\omega_\oplus \times r_{\text{ECI}}$, and meteorological wind adds $w_{\text{ECI}}$:
$$v_{\text{rel, ECI}} = v_{\text{ECI}} - (\omega_\oplus \times r_{\text{ECI}}) - w_{\text{ECI}}$$
Dynamic pressure $q = \frac{1}{2}\rho \|v_{\text{rel, ECI}}\|^2$ and aerodynamic forces/moments are then computed in the Vehicle Body frame via $v_{\text{rel, body}} = R_{IB}^T v_{\text{rel, ECI}}$.
