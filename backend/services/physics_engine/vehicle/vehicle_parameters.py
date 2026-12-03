"""Vehicle parameter dataclasses for 6-DOF simulation."""
from dataclasses import dataclass, field
from typing import List


@dataclass
class StageParameters:
    """Single rocket stage engineering parameters (SI units)."""

    stage_number: int
    name: str
    dry_mass_kg: float
    propellant_mass_kg: float
    thrust_vac_n: float
    thrust_sl_n: float
    isp_vac_s: float
    isp_sl_s: float
    burn_duration_s: float
    length_m: float = 8.0
    diameter_m: float = 1.2


@dataclass
class AeroParameters:
    """Illustrative aerodynamic coefficients for educational 6-DOF vehicle."""

    reference_area_m2: float
    reference_length_m: float
    cd_subsonic: float = 0.28
    cd_transonic_peak: float = 0.58
    cd_supersonic: float = 0.34
    cn_alpha: float = 2.8
    static_margin_m: float = 0.8
    damping_coeff: float = 0.35


@dataclass
class VehicleParameters:
    """Complete 6-DOF vehicle configuration with provenance metadata."""

    name: str
    stages: List[StageParameters]
    aerodynamics: AeroParameters
    payload_mass_kg: float = 150.0
    center_of_mass_m: float = 7.5  # From aft base along +X_b
    parameter_source: str = "SYNTHETIC_EDUCATIONAL_MODEL"
    operational_vehicle: bool = False
    flight_certified: bool = False
    assumptions: List[str] = field(default_factory=list)
