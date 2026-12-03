"""Stage propulsion, mass depletion, and inertia variation model (SI units)."""
from dataclasses import dataclass
from typing import List, Optional, Tuple
import numpy as np

G0 = 9.80665  # Standard gravity [m/s^2]
P_SL = 101325.0  # Sea-level standard pressure [Pa]


@dataclass
class StageSpec:
    """Single rocket stage engineering specification (SI units)."""

    stage_number: int
    name: str
    dry_mass_kg: float
    propellant_mass_kg: float
    thrust_vac_n: float
    thrust_sl_n: float
    isp_vac_s: float
    isp_sl_s: float
    burn_duration_s: float
    length_m: float = 10.0
    diameter_m: float = 1.2


@dataclass
class PropulsionState:
    """Instantaneous propulsion and mass-inertia state at time t."""

    active_stage: Optional[int]
    total_mass_kg: float
    propellant_remaining_kg: float
    thrust_n: float
    mass_flow_kg_s: float
    inertia_diag_kg_m2: np.ndarray
    flight_phase: str


def evaluate_propulsion(
    t_s: float,
    stages: List[StageSpec],
    payload_mass_kg: float,
    atmospheric_pressure_pa: float,
) -> PropulsionState:
    """Compute active stage, mass, thrust, and inertia tensor at time t_s [s]."""
    if not stages:
        m = max(1.0, payload_mass_kg)
        return PropulsionState(
            active_stage=None,
            total_mass_kg=m,
            propellant_remaining_kg=0.0,
            thrust_n=0.0,
            mass_flow_kg_s=0.0,
            inertia_diag_kg_m2=np.array([0.5 * m, 2.0 * m, 2.0 * m], dtype=np.float64),
            flight_phase="COAST",
        )

    # Determine cumulative burn windows
    t_cursor = 0.0
    active_idx: Optional[int] = None
    burn_elapsed = 0.0

    for idx, st in enumerate(stages):
        t_end = t_cursor + st.burn_duration_s
        if t_s < t_end:
            active_idx = idx
            burn_elapsed = max(0.0, t_s - t_cursor)
            break
        t_cursor = t_end

    # Sum remaining stages' masses (jettisoned stages are dropped)
    if active_idx is None:
        # All stages burned out; only final stage dry mass + payload remain
        last_stage = stages[-1]
        total_mass = last_stage.dry_mass_kg + payload_mass_kg
        r_cyl = 0.5 * last_stage.diameter_m
        l_cyl = last_stage.length_m
        ixx = 0.5 * total_mass * r_cyl * r_cyl
        iyy = (1.0 / 12.0) * total_mass * (3.0 * r_cyl * r_cyl + l_cyl * l_cyl)
        return PropulsionState(
            active_stage=None,
            total_mass_kg=total_mass,
            propellant_remaining_kg=0.0,
            thrust_n=0.0,
            mass_flow_kg_s=0.0,
            inertia_diag_kg_m2=np.array([ixx, iyy, iyy], dtype=np.float64),
            flight_phase="COAST",
        )

    st = stages[active_idx]
    frac_burned = min(1.0, burn_elapsed / max(1e-6, st.burn_duration_s))
    prop_rem_active = st.propellant_mass_kg * (1.0 - frac_burned)

    # Total propellant remaining across active + upper stages
    upper_mass = sum(s.dry_mass_kg + s.propellant_mass_kg for s in stages[active_idx + 1 :])
    total_prop_rem = prop_rem_active + sum(s.propellant_mass_kg for s in stages[active_idx + 1 :])
    total_mass = st.dry_mass_kg + prop_rem_active + upper_mass + payload_mass_kg

    # Pressure-interpolated thrust: T = T_vac - (T_vac - T_sl) * (P_atm / P_SL)
    p_ratio = min(1.0, max(0.0, atmospheric_pressure_pa / P_SL))
    thrust_n = st.thrust_vac_n - (st.thrust_vac_n - st.thrust_sl_n) * p_ratio
    mass_flow = st.propellant_mass_kg / max(1e-6, st.burn_duration_s)

    # Approximate cylindrical inertia tensor for remaining stack
    r_cyl = 0.5 * st.diameter_m
    l_total = sum(s.length_m for s in stages[active_idx:])
    ixx = max(1.0, 0.5 * total_mass * r_cyl * r_cyl)
    iyy = max(1.0, (1.0 / 12.0) * total_mass * (3.0 * r_cyl * r_cyl + l_total * l_total))

    phase = f"STAGE_{st.stage_number}_BURN"
    return PropulsionState(
        active_stage=st.stage_number,
        total_mass_kg=float(total_mass),
        propellant_remaining_kg=float(total_prop_rem),
        thrust_n=float(thrust_n),
        mass_flow_kg_s=float(mass_flow),
        inertia_diag_kg_m2=np.array([ixx, iyy, iyy], dtype=np.float64),
        flight_phase=phase,
    )
