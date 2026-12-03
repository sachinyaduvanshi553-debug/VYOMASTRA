"""Strict data authenticity and provenance classification schemas."""
from typing import Literal, Optional
from pydantic import BaseModel

ProvenanceClass = Literal[
    "REAL_MEASURED",
    "REAL_PUBLISHED",
    "VIDEO_EXTRACTED",
    "REAL_DERIVED",
    "SIMULATOR_RECONSTRUCTED",
    "SYNTHETIC_SIMULATED",
    "UNKNOWN_PROVENANCE",
]

ELIGIBLE_REAL_TRAINING_CLASSES = {
    "REAL_MEASURED",
    "REAL_PUBLISHED",
    "VIDEO_EXTRACTED",
    "REAL_DERIVED",
}


class ProvenanceRecord(BaseModel):
    source_name: str
    source_url: str
    license: str
    provenance_class: ProvenanceClass
    download_timestamp_utc: str
    sha256_checksum: str
    file_size_bytes: int
    original_filename: str
    processing_status: str = "RAW_PRESERVED"
    associated_flight_id: Optional[str] = None
    extraction_quality_flag: Optional[str] = None
