"""Real data schemas."""
from .flight_metadata import RealFlightMetadata
from .measurement_schema import MeasurementFieldSpec
from .provenance_schema import ELIGIBLE_REAL_TRAINING_CLASSES, ProvenanceClass, ProvenanceRecord
from .telemetry_schema import RealTelemetrySample

__all__ = [
    "ELIGIBLE_REAL_TRAINING_CLASSES",
    "MeasurementFieldSpec",
    "ProvenanceClass",
    "ProvenanceRecord",
    "RealFlightMetadata",
    "RealTelemetrySample",
]
