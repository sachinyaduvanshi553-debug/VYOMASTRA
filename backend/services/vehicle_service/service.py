"""Vehicle and Propulsion Service with documented educational presets."""
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate


DOCUMENTED_PRESETS = [
    {
        "name": "PSLV (Reference Preset)",
        "manufacturer": "ISRO",
        "category": "EDUCATIONAL_PRESET",
        "num_stages": 4,
        "max_payload_leo_kg": 3800.0,
        "length_m": 44.0,
        "diameter_m": 2.8,
        "stages": [
            {"stage_number": 1, "name": "PS1 (S139)", "propellant_type": "Solid (HTPB)", "notes": "Detailed thrust curve & inertia not publicly available."},
            {"stage_number": 2, "name": "PS2 (Vikas)", "propellant_type": "Liquid (UH25/N2O4)"},
            {"stage_number": 3, "name": "PS3 (S7)", "propellant_type": "Solid (HTPB)"},
            {"stage_number": 4, "name": "PS4", "propellant_type": "Liquid (MMH/MON-3)"},
        ],
        "is_preset": True,
        "is_complete_6dof_model": False,
        "unavailable_parameters": [
            "stage_dry_mass_kg",
            "thrust_curve",
            "inertia_tensor",
            "aerodynamic_coefficients",
            "centre_of_mass",
            "centre_of_pressure",
        ],
        "missing_data_explanation": (
            "Public ISRO launch brochures list overall geometry and stage architecture, but "
            "proprietary thrust-time curves, Mach-dependent aerodynamic coefficients, CoM/CoP schedules, "
            "and 6-DOF inertia tensors are unavailable. Configure a custom educational vehicle for full 6-DOF runs."
        ),
        "data_source": "ISRO Public Launch Vehicle Overview (Educational Reference)",
    },
    {
        "name": "LVM3 (Reference Preset)",
        "manufacturer": "ISRO",
        "category": "EDUCATIONAL_PRESET",
        "num_stages": 3,
        "max_payload_leo_kg": 8000.0,
        "length_m": 43.5,
        "diameter_m": 4.0,
        "stages": [
            {"stage_number": 1, "name": "S200 Solid Boosters (x2)", "propellant_type": "Solid (HTPB)"},
            {"stage_number": 2, "name": "L110 Core (Vikas x2)", "propellant_type": "Liquid (UH25/N2O4)"},
            {"stage_number": 3, "name": "C25 Cryogenic Upper Stage (CE-20)", "propellant_type": "Cryogenic (LOX/LH2)"},
        ],
        "is_preset": True,
        "is_complete_6dof_model": False,
        "unavailable_parameters": [
            "stage_dry_mass_kg",
            "thrust_curve",
            "inertia_tensor",
            "aerodynamic_coefficients",
            "centre_of_mass",
            "centre_of_pressure",
        ],
        "missing_data_explanation": (
            "Full 6-DOF aerodynamic tables, mass-depletion inertia tensors, and detailed throttling "
            "curves are not publicly released. Marked incomplete for full 6-DOF simulation."
        ),
        "data_source": "ISRO LVM3 Public Fact Sheet (Educational Reference)",
    },
    {
        "name": "Falcon 9 Block 5 (Reference Preset)",
        "manufacturer": "SpaceX",
        "category": "EDUCATIONAL_PRESET",
        "num_stages": 2,
        "max_payload_leo_kg": 22800.0,
        "length_m": 70.0,
        "diameter_m": 3.7,
        "stages": [
            {"stage_number": 1, "name": "First Stage (Merlin 1D x9)", "propellant_type": "LOX / RP-1", "num_engines": 9},
            {"stage_number": 2, "name": "Second Stage (MVac)", "propellant_type": "LOX / RP-1", "num_engines": 1},
        ],
        "is_preset": True,
        "is_complete_6dof_model": False,
        "unavailable_parameters": [
            "stage_dry_mass_kg",
            "thrust_curve",
            "inertia_tensor",
            "aerodynamic_coefficients",
            "centre_of_mass",
            "centre_of_pressure",
        ],
        "missing_data_explanation": (
            "SpaceX Falcon User's Guide provides high-level dimensions and payload envelopes; "
            "detailed structural mass breakdown, aero tables, and inertia tensors are proprietary."
        ),
        "data_source": "SpaceX Falcon User's Guide (Educational Reference)",
    },
    {
        "name": "Electron (Reference Preset)",
        "manufacturer": "Rocket Lab",
        "category": "EDUCATIONAL_PRESET",
        "num_stages": 2,
        "max_payload_leo_kg": 300.0,
        "length_m": 18.0,
        "diameter_m": 1.2,
        "stages": [
            {"stage_number": 1, "name": "Stage 1 (Rutherford x9)", "propellant_type": "LOX / Kerosene", "num_engines": 9},
            {"stage_number": 2, "name": "Stage 2 (Rutherford Vac)", "propellant_type": "LOX / Kerosene", "num_engines": 1},
        ],
        "is_preset": True,
        "is_complete_6dof_model": False,
        "unavailable_parameters": [
            "stage_dry_mass_kg",
            "thrust_curve",
            "inertia_tensor",
            "aerodynamic_coefficients",
            "centre_of_mass",
            "centre_of_pressure",
        ],
        "missing_data_explanation": (
            "Rocket Lab Payload User's Guide provides dimensions and nominal capacity; "
            "proprietary 6-DOF aero and inertia data are not published."
        ),
        "data_source": "Rocket Lab Electron Payload User's Guide (Educational Reference)",
    },
]


def seed_documented_presets(db: Session) -> None:
    """Insert documented educational vehicle presets if not already present."""
    for preset in DOCUMENTED_PRESETS:
        existing = db.query(Vehicle).filter(Vehicle.name == preset["name"]).first()
        if not existing:
            db.add(Vehicle(**preset))
    db.commit()


def list_vehicles(db: Session) -> List[Vehicle]:
    return db.query(Vehicle).order_by(Vehicle.is_preset.desc(), Vehicle.name.asc()).all()


def get_vehicle(db: Session, vehicle_id: str) -> Optional[Vehicle]:
    return db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()


def create_vehicle(db: Session, payload: VehicleCreate) -> Vehicle:
    data = payload.model_dump()
    vehicle = Vehicle(**data)
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle
