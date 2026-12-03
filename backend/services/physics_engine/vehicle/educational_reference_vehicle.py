"""VYM-EDU-1: Synthetic Educational 6-DOF Reference Vehicle.

EXPLICIT NON-FLIGHT-USE DESIGNATION:
- parameter_source = "SYNTHETIC_EDUCATIONAL_MODEL"
- operational_vehicle = False
- flight_certified = False
"""
from .vehicle_parameters import AeroParameters, StageParameters, VehicleParameters


def get_vym_edu_1(payload_mass_kg: float = 150.0) -> VehicleParameters:
    """Return the internally consistent synthetic educational 2-stage vehicle VYM-EDU-1."""
    return VehicleParameters(
        name="VYM-EDU-1 (Educational 6-DOF Reference)",
        payload_mass_kg=payload_mass_kg,
        center_of_mass_m=7.8,
        parameter_source="SYNTHETIC_EDUCATIONAL_MODEL",
        operational_vehicle=False,
        flight_certified=False,
        stages=[
            StageParameters(
                stage_number=1,
                name="Stage 1 (Edu Booster)",
                dry_mass_kg=1350.0,
                propellant_mass_kg=11200.0,
                thrust_vac_n=285000.0,
                thrust_sl_n=252000.0,
                isp_vac_s=310.0,
                isp_sl_s=275.0,
                burn_duration_s=115.0,
                length_m=10.5,
                diameter_m=1.2,
            ),
            StageParameters(
                stage_number=2,
                name="Stage 2 (Edu Sustainer)",
                dry_mass_kg=500.0,
                propellant_mass_kg=3000.0,
                thrust_vac_n=62000.0,
                thrust_sl_n=45000.0,
                isp_vac_s=335.0,
                isp_sl_s=245.0,
                burn_duration_s=140.0,
                length_m=6.0,
                diameter_m=1.2,
            ),
        ],
        aerodynamics=AeroParameters(
            reference_area_m2=1.131,
            reference_length_m=16.5,
            cd_subsonic=0.28,
            cd_transonic_peak=0.58,
            cd_supersonic=0.34,
            cn_alpha=2.8,
            static_margin_m=0.8,
            damping_coeff=0.35,
        ),
        assumptions=[
            "Axisymmetric cylindrical inertia approximation (diagonal inertia tensor).",
            "Constant mass flow per stage during burn window.",
            "Illustrative piecewise-linear Mach drag curve; not wind-tunnel calibrated.",
            "Instantaneous stage separation at Stage 1 burnout.",
        ],
    )
