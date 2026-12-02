"""Vehicle and propulsion database model."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON
from app.database.session import Base


class Vehicle(Base):
    """Persistent launch vehicle configuration record."""

    __tablename__ = "vehicles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(120), unique=True, nullable=False, index=True)
    manufacturer = Column(String(120), nullable=False)
    category = Column(String(64), nullable=False, default="EDUCATIONAL_PRESET")  # EDUCATIONAL_PRESET or CUSTOM
    num_stages = Column(Integer, nullable=False)

    # Documented aggregate mass & geometry properties (None = unavailable / not documented)
    dry_mass_kg = Column(Float, nullable=True)
    propellant_mass_kg = Column(Float, nullable=True)
    max_payload_leo_kg = Column(Float, nullable=True)
    reference_area_m2 = Column(Float, nullable=True)
    length_m = Column(Float, nullable=True)
    diameter_m = Column(Float, nullable=True)

    # Structured stage, propulsion, inertia, and aero data (None/partial when unavailable)
    stages = Column(JSON, nullable=False, default=list)
    aerodynamic_coefficients = Column(JSON, nullable=True)
    inertia_tensor = Column(JSON, nullable=True)

    # Scientific provenance & completeness tracking (Section 7 & 29)
    is_preset = Column(Boolean, nullable=False, default=False)
    is_complete_6dof_model = Column(Boolean, nullable=False, default=False)
    unavailable_parameters = Column(JSON, nullable=False, default=list)
    missing_data_explanation = Column(Text, nullable=True)
    data_source = Column(String(255), nullable=False, default="USER_CUSTOM")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
