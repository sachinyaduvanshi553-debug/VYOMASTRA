"""Dataset metadata, job status, and quality report schemas."""
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

JobStatus = Literal["QUEUED", "RUNNING", "COMPLETED", "FAILED", "CANCELLED"]


class DatasetMetadata(BaseModel):
    dataset_id: str
    dataset_name: str
    dataset_version: str = "1.0.0"
    job_status: JobStatus = "QUEUED"
    created_at_utc: str
    completed_at_utc: Optional[str] = None
    physics_engine_version: str = "0.4.0-6dof"
    vehicle_name: str
    environment_source: str
    dataset_seed: int
    sample_dt_s: float
    input_history_s: float
    prediction_horizons_s: List[float]
    scenario_count: int = 0
    total_samples: int = 0
    size_bytes: int = 0
    coordinate_frames: Dict[str, str] = Field(
        default_factory=lambda: {
            "position_velocity_acceleration": "ECI (m, m/s, m/s^2)",
            "quaternion": "Body-to-ECI scalar-first [qw, qx, qy, qz]",
            "angular_velocity": "Body [p, q, r] (rad/s)",
            "wind": "Local ENU (m/s)",
        }
    )
    split_methodology: str = "SCENARIO_INDEPENDENT_DETERMINISTIC"
    split_counts: Dict[str, int] = Field(default_factory=dict)
    git_commit: Optional[str] = None
    validation_status: str = "PENDING"
    ai_model_status: str = "AI MODEL: NOT TRAINED"
    error_message: Optional[str] = None
    limitations: List[str] = Field(
        default_factory=lambda: [
            "Generated exclusively from synthetic VYM-EDU-1 6-DOF model; not real flight telemetry.",
            "AI models are NOT TRAINED in Phase 7; dataset is prepared for future Phase 8+ training.",
        ]
    )
