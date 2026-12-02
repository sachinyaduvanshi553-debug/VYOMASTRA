"""Mission database model."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, Text, JSON
from app.database.session import Base


class Mission(Base):
    """Persistent mission configuration record."""

    __tablename__ = "missions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_identifier = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    mission_type = Column(String(50), nullable=False)  # LEO, SSO, Polar, GTO, GEO, Lunar, Interplanetary, Custom
    vehicle_id = Column(String(36), nullable=True, index=True)
    vehicle_name = Column(String(120), nullable=False)

    # Launch site parameters
    launch_site_name = Column(String(150), nullable=False)
    latitude_deg = Column(Float, nullable=False)
    longitude_deg = Column(Float, nullable=False)
    launch_altitude_m = Column(Float, nullable=False, default=0.0)
    launch_azimuth_deg = Column(Float, nullable=False, default=90.0)
    launch_datetime_utc = Column(String(64), nullable=False)

    # Target orbit & payload
    target_orbit_type = Column(String(50), nullable=False)
    target_altitude_km = Column(Float, nullable=True)
    target_inclination_deg = Column(Float, nullable=True)
    target_eccentricity = Column(Float, nullable=True, default=0.0)
    payload_mass_kg = Column(Float, nullable=False)

    # Simulation parameters
    simulation_duration_s = Column(Float, nullable=False, default=600.0)
    simulation_mode = Column(String(20), nullable=False, default="6-DOF")  # 3-DOF or 6-DOF
    atmospheric_model = Column(String(64), nullable=False, default="US_STANDARD_1976")
    integrator = Column(String(32), nullable=False, default="RK45")

    notes = Column(Text, nullable=True)
    extra_config = Column(JSON, nullable=True)
    status = Column(String(32), nullable=False, default="CONFIGURED")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
