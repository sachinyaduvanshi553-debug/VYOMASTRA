"""Real-data validation."""
from .provenance_validator import generate_real_data_quality_report, is_eligible_for_real_training

__all__ = ["generate_real_data_quality_report", "is_eligible_for_real_training"]
