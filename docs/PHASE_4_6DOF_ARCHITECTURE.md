# VYOMASTRA — Phase 4: 6-DOF Physics Engine Architecture

## Package Structure (`backend/services/physics_engine/`)

```
physics_engine/
├── core/
│   ├── constants.py       # WGS84, GM, J2, G0, standard air constants (SI)
│   ├── units.py           # SI unit definitions & conversion helpers
│   ├── frames.py          # ReferenceFrame enum (ECI, ECEF, ENU, BODY)
│   ├── state.py           # RigidBodyState dataclass & 13-element ODE packing
│   └── transformations.py # Geodetic<->ECEF, ECEF<->ECI, ENU, quaternion math
├── dynamics/
│   ├── translational.py   # Newton's 2nd law in ECI
│   ├── rotational.py      # Euler rigid-body equation + quaternion kinematics
│   └── six_dof.py         # Coupled 13-state derivative assembler
├── forces/
│   ├── gravity.py         # Central + J2 gravity model (configurable)
│   ├── aerodynamic.py     # Co-rotating atmosphere drag, normal force & moments
│   ├── propulsion.py      # Stage thrust, pressure interpolation & mass flow
│   └── force_moments.py   # Aggregated force/moment state container
├── vehicle/
│   ├── vehicle_parameters.py          # StageParameters, AeroParameters, VehicleParameters
│   ├── mass_properties.py             # Cylindrical inertia tensor & PD validation
│   └── educational_reference_vehicle.py # VYM-EDU-1 synthetic reference model
├── environment/
│   ├── atmosphere.py      # US Standard Atmosphere 1976 (0-86 km) + >86 km extension
│   └── environment_state.py
├── integration/
│   ├── numerical_integrator.py # SciPy solve_ivp wrapper (RK45 / DOP853)
│   └── simulation_events.py    # Ground-impact terminal event
├── simulation/
│   ├── simulation_config.py
│   ├── simulation_result.py
│   └── simulation_engine.py    # Central run_simulation(...) interface
└── validation/
    ├── analytical_cases.py     # Zero-force & principal-axis verification
    └── numerical_checks.py     # Post-run finiteness, mass & quaternion checks
```
