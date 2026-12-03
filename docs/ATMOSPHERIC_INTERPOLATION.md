# VYOMASTRA — Atmospheric Interpolation & Unit Conversions

## 1. Geopotential to Geometric Altitude
$$z = \frac{R_E \, h}{R_E - h}, \qquad R_E = 6356766.0\text{ m}$$
Where ERA5 provides geopotential $\Phi$ ($\text{m}^2/\text{s}^2$), $h = \Phi / g_0$ with $g_0 = 9.80665\text{ m/s}^2$.

## 2. Meteorological Wind Direction to ENU Components
Given wind speed $V$ and meteorological direction $\theta_{\text{from}}$ (clockwise from North, direction wind blows FROM):
$$u_{\text{East}} = -V \sin(\theta_{\text{from}}), \qquad v_{\text{North}} = -V \cos(\theta_{\text{from}})$$

## 3. Vertical Interpolation & Out-of-Range Policy
- **Temperature & Wind ($T, u, v, w$)**: Linear interpolation across sorted valid altitude levels.
- **Pressure & Density ($P, \rho$)**: Log-linear interpolation ($\exp(\text{interp}(z, \ln P))$) to preserve hydrostatic exponential structure.
- **Out-of-Range Policy**: Above/below profile bounds, explicitly falls back to US Standard Atmosphere 1976 (`wind = 0`) with `quality_flag = "OUT_OF_RANGE_US76_FALLBACK"`.
