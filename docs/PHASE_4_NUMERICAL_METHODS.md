# VYOMASTRA — Phase 4: Numerical Methods

## Integrator Abstraction (`scipy.integrate.solve_ivp`)
- **Supported Methods**:
  - `RK45`: Explicit Runge-Kutta method of order 5(4) (default).
  - `DOP853`: Explicit Runge-Kutta method of order 8(5,3) for higher-accuracy checks.
- **Default Tolerances**: `rtol = 1e-6`, `atol = 1e-8`, `max_step = 10.0 s`, `sample_dt = 2.0 s`.
- **Event Handling**: Terminal ground-impact event triggers when geodetic altitude drops below $0\text{ m}$ for $t > 5.0\text{ s}$.
- **Stability Guards**:
  - Rejects non-finite initial state vectors (`ValueError`).
  - Raises `RuntimeError` if `solve_ivp` fails or yields non-finite states.
  - Validates positive mass and positive-definite 3x3 inertia tensor at every step.
  - Applies Baumgarte-style quaternion norm stabilization $\dot{q} += 0.5(1 - \|q\|^2)q$.
