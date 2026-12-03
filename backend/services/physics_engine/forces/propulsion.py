"""Configurable propulsion, mass consumption, and inertia interface (SI units)."""
from dataclasses import dataclass
from typing import List, Optional
import numpy as np
from ..core.constants import P_SEA_LEVEL_PA
from ..vehicle.mass_properties import compute_cylinder_inertia_tensor
from ..vehicle.vehicle_parameters import StageParameters


@dataclass
class PropulsionOutput:
    active_stage: Optional[int]
    engine_active: bool
    total_mass_kg: float
    propellant_remaining_kg: float
    thrust_body_n: np.ndarray
    mass_flow_kg_s: float
    inertia_tensor_kg_m2: np.ndarray
    flight_phase: str


def evaluate_stage_propulsion(
    t_s: float,
    stages: List[StageParameters],
    payload_mass_kg: float,
    atmospheric_pressure_pa: float,
) -> PropulsionOutput:
    """Evaluate thrust, propellant remaining, total mass, and inertia tensor at time t_s [s]."""
    if not stages:
        m = max(1.0, payload_mass_kg)
        return PropulsionOutput(
            active_stage=None,
            engine_active=False,
            total_mass_kg=m,
            propellant_remaining_kg=0.0,
            thrust_body_n=np.zeros(3, dtype=np.float64),
            mass_flow_kg_s=0.0,
            inertia_tensor_kg_m2=compute_cylinder_inertia_tensor(m, 0.5, 2.0),
            flight_phase="COAST",
        )

    t_cursor = 0.0
    active_idx: Optional[int] = None
    burn_elapsed = 0.0
    for idx, st in enumerate(stages):
        if t_s < t_cursor + st.burn_duration_s:
            active_idx = idx
            burn_elapsed = max(0.0, t_s - t_cursor)
            break
        t_cursor += st.burn_duration_s

    if active_idx is None:
        last = stages[-1]
        m_final = max(1.0, last.dry_mass_kg + payload_mass_kg)
        return PropulsionOutput(
            active_stage=None,
            engine_active=False,
            total_mass_kg=m_final,
            propellant_remaining_kg=0.0,
            thrust_body_n=np.zeros(3, dtype=np.float64),
            mass_flow_kg_s=0.0,
            inertia_tensor_kg_m2=compute_cylinder_inertia_tensor(m_final, 0.5 * last.diameter_m, last.length_m),
            flight_phase="COAST",
        )

    st = stages[active_idx]
    frac = min(1.0, burn_elapsed / max(1e-6, st.burn_duration_s))
    prop_active_rem = st.propellant_mass_kg * (1.0 - frac)
    upper_mass = sum(s.dry_mass_kg + s.propellant_mass_kg for s in stages[active_idx + 1 :])
    total_prop_rem = prop_active_rem + sum(s.propellant_mass_kg for s in stages[active_idx + 1 :])
    total_mass = max(1.0, st.dry_mass_kg + prop_active_rem + upper_mass + payload_mass_kg)

    p_ratio = min(1.0, max(0.0, atmospheric_pressure_pa / P_SEA_LEVEL_PA))
    thrust_mag = st.thrust_vac_n - (st.thrust_vac_n - st.thrust_sl_n) * p_ratio
    mass_flow = st.propellant_mass_kg / max(1e-6, st.burn_duration_s)

    l_total = sum(s.length_m for s in stages[active_idx:])
    inertia = compute_cylinder_inertia_tensor(total_mass, 0.5 * st.diameter_m, l_total)

    return PropulsionOutput(
        active_stage=st.stage_number,
        engine_active=True,
        total_mass_kg=float(total_mass),
        propellant_remaining_kg=float(total_prop_rem),
        thrust_body_n=np.array([thrust_mag, 0.0, 0.0], dtype=np.float64),
        mass_flow_kg_s=float(mass_flow),
        inertia_tensor_kg_m2=inertia,
        flight_phase=f"STAGE_{st.stage_number}_BURN",
    )
