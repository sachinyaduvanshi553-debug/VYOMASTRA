"""Dataset generation configuration schemas."""
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator

ScenarioCategory = Literal[
    "NOMINAL",
    "VARIED_ATTITUDE",
    "VARIED_ANGULAR_RATE",
    "VARIED_LAUNCH_SITE",
    "VARIED_ATMOSPHERE",
    "VARIED_WIND",
    "VARIED_MASS",
    "VARIED_DURATION",
    "VARIED_SAMPLING",
    "PERTURBED_OFF_NOMINAL",
]


class DatasetGenerationConfig(BaseModel):
    """Configuration for generating a reproducible synthetic 6-DOF trajectory dataset."""

    dataset_name: str = Field(..., min_length=2, max_length=80)
    vehicle_name: str = "VYM-EDU-1 (Educational 6-DOF Reference)"
    scenario_count: int = Field(default=8, ge=3, le=200)
    scenario_categories: List[ScenarioCategory] = Field(
        default_factory=lambda: [
            "NOMINAL",
            "VARIED_ATTITUDE",
            "VARIED_ANGULAR_RATE",
            "VARIED_LAUNCH_SITE",
            "VARIED_WIND",
            "VARIED_MASS",
        ]
    )
    environment_provider: str = "us76"
    duration_s: float = Field(default=120.0, ge=20.0, le=600.0)
    sample_dt_s: float = Field(default=1.0, ge=0.2, le=10.0)
    integrator: Literal["RK45", "DOP853"] = "RK45"
    rtol: float = Field(default=1e-6, gt=1e-12, le=1e-2)
    atol: float = Field(default=1e-8, gt=1e-14, le=1e-3)

    # Sequence / horizon research parameters
    input_history_s: float = Field(default=10.0, ge=2.0, le=120.0)
    prediction_horizons_s: List[float] = Field(default_factory=lambda: [15.0, 30.0, 60.0])

    # Reproducible split ratios (scenario-level)
    dataset_seed: int = Field(default=42, ge=0, le=2**31 - 1)
    train_ratio: float = Field(default=0.70, gt=0.1, lt=0.95)
    val_ratio: float = Field(default=0.15, gt=0.0, lt=0.5)
    test_ratio: float = Field(default=0.15, gt=0.0, lt=0.5)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def _check_ratios(self) -> "DatasetGenerationConfig":
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if abs(total - 1.0) > 1e-4:
            raise ValueError(f"train_ratio + val_ratio + test_ratio must sum to 1.0, got {total}")
        return self
